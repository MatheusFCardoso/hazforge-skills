#!/usr/bin/env python3
"""Validate JSON Lines events against java-api-logging-standards contract v1."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, TextIO

REQUIRED = (
    "schema.version",
    "timestamp",
    "level",
    "service.name",
    "deployment.environment",
    "event.name",
    "message",
)
LEVELS = {"TRACE", "DEBUG", "INFO", "WARN", "ERROR"}
EVENT_NAME = re.compile(r"^[a-z][a-z0-9]*(?:\.[a-z][a-z0-9]*)+$")
UTC_TIMESTAMP = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$"
)
TRACE_ID = re.compile(r"^[0-9a-f]{32}$")
SPAN_ID = re.compile(r"^[0-9a-f]{16}$")
HTTP_EVENTS = {"http.request.completed", "http.request.failed"}
SECRET_KEY = re.compile(
    r"(?:^|[._-])(password|passwd|secret|token|api[._-]?key|authorization|cookie|private[._-]?key)(?:$|[._-])",
    re.IGNORECASE,
)
SECRET_VALUE_PATTERNS = (
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{8,}", re.IGNORECASE),
    re.compile(r"\bBasic\s+[A-Za-z0-9+/=]{8,}", re.IGNORECASE),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"\b(?:password|passwd|secret|token|api[_-]?key)\s*[=:]\s*[^\s,;]{4,}", re.IGNORECASE),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate contract v1 JSONL without network access or dependencies."
    )
    parser.add_argument("input", help="JSONL file path or '-' for stdin")
    parser.add_argument(
        "--allow-stack",
        action="store_true",
        help="Allow error.stack when policy explicitly permits it.",
    )
    return parser.parse_args()


def is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def valid_utc_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not UTC_TIMESTAMP.fullmatch(value):
        return False
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return False
    return parsed.utcoffset() is not None and parsed.utcoffset().total_seconds() == 0


def walk_strings(value: Any, path: str = "") -> Iterable[tuple[str, str]]:
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            yield from walk_strings(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_strings(child, f"{path}[{index}]")
    elif isinstance(value, str):
        yield path, value


def validate_event(event: Any, allow_stack: bool) -> list[str]:
    errors: list[str] = []
    if not isinstance(event, dict):
        return ["top-level JSON value must be an object"]

    for field in REQUIRED:
        if field not in event:
            errors.append(f"missing required field: {field}")

    if event.get("schema.version") != "1.0":
        errors.append("schema.version must be the string '1.0'")
    if not valid_utc_timestamp(event.get("timestamp")):
        errors.append("timestamp must be a valid ISO 8601/RFC 3339 UTC value ending in Z")
    if event.get("level") not in LEVELS:
        errors.append(f"level must be one of: {', '.join(sorted(LEVELS))}")

    for field in ("service.name", "deployment.environment", "message"):
        if field in event and not is_nonempty_string(event[field]):
            errors.append(f"{field} must be a non-empty string")

    event_name = event.get("event.name")
    if not isinstance(event_name, str) or not EVENT_NAME.fullmatch(event_name):
        errors.append("event.name must be a stable lowercase dotted name")

    trace_present = "trace_id" in event
    span_present = "span_id" in event
    if trace_present != span_present:
        errors.append("trace_id and span_id must appear together")
    if trace_present and not TRACE_ID.fullmatch(str(event["trace_id"])):
        errors.append("trace_id must be 32 lowercase hexadecimal characters")
    elif trace_present and event["trace_id"] == "0" * 32:
        errors.append("trace_id must not be the all-zero invalid identifier")
    if span_present and not SPAN_ID.fullmatch(str(event["span_id"])):
        errors.append("span_id must be 16 lowercase hexadecimal characters")
    elif span_present and event["span_id"] == "0" * 16:
        errors.append("span_id must not be the all-zero invalid identifier")

    if event_name in HTTP_EVENTS:
        method = event.get("http.request.method")
        if not isinstance(method, str) or not re.fullmatch(r"[A-Z]+", method):
            errors.append("HTTP events require uppercase http.request.method")
        route = event.get("http.route")
        if not is_nonempty_string(route):
            errors.append("HTTP events require non-empty http.route")
        elif "?" in route or "://" in route:
            errors.append("http.route must be a parameterized route, not a URL or query string")
        status = event.get("http.response.status_code")
        if isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599:
            errors.append("HTTP events require integer http.response.status_code from 100 to 599")
        duration = event.get("duration_ms")
        if (
            isinstance(duration, bool)
            or not isinstance(duration, (int, float))
            or not math.isfinite(duration)
            or duration < 0
        ):
            errors.append("HTTP events require finite non-negative numeric duration_ms")

    if (isinstance(event_name, str) and event_name.endswith(".failed")) or event.get("level") == "ERROR":
        if not is_nonempty_string(event.get("error.type")):
            errors.append("failed events and ERROR logs require non-empty error.type")

    if "error.stack" in event and not allow_stack:
        errors.append("error.stack is forbidden unless --allow-stack is explicitly used")

    for path, value in walk_strings(event):
        if SECRET_KEY.search(path):
            errors.append(f"potential secret-bearing field is forbidden: {path}")
        for pattern in SECRET_VALUE_PATTERNS:
            if pattern.search(value):
                errors.append(f"potential secret detected in string field: {path}")
                break
        if ("\r" in value or "\n" in value) and not (
            path == "error.stack" and allow_stack
        ):
            errors.append(f"control newline detected in string field: {path}")

    return list(dict.fromkeys(errors))


def validate_stream(stream: TextIO, source: str, allow_stack: bool) -> tuple[int, int]:
    events = 0
    failures = 0
    for line_number, raw_line in enumerate(stream, start=1):
        if not raw_line.strip():
            continue
        events += 1
        try:
            event = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            failures += 1
            print(f"{source}:{line_number}: invalid JSON: {exc.msg}", file=sys.stderr)
            continue
        errors = validate_event(event, allow_stack)
        if errors:
            failures += 1
            for error in errors:
                print(f"{source}:{line_number}: {error}", file=sys.stderr)
    if events == 0:
        print(f"{source}: no JSON events found", file=sys.stderr)
        failures += 1
    return events, failures


def main() -> int:
    args = parse_args()
    if args.input == "-":
        events, failures = validate_stream(sys.stdin, "<stdin>", args.allow_stack)
    else:
        path = Path(args.input)
        try:
            with path.open("r", encoding="utf-8") as stream:
                events, failures = validate_stream(stream, str(path), args.allow_stack)
        except OSError as exc:
            print(f"{path}: cannot read input: {exc}", file=sys.stderr)
            return 2

    if failures:
        print(f"FAIL: {failures} of {events} event(s) invalid", file=sys.stderr)
        return 1
    print(f"OK: {events} event(s) conform to contract v1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
