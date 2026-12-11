"""Validate the Hazforge skill catalog. Uses only Python and Git."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
SHA = re.compile(r"[a-f0-9]{40}")


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def fields(value, keys, context):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"{context}: expected fields {', '.join(keys)}")


def slug(value, context):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError(f"{context}: expected a lowercase directory slug")


def version_key(value):
    if not isinstance(value, str) or not VERSION.fullmatch(value):
        raise ValueError(f"invalid stable SemVer: {value!r}")
    return tuple(map(int, value.split(".")))


def git(root, *args):
    result = subprocess.run(
        ["git", *args], cwd=root, text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout


def load(raw):
    return json.loads(raw, object_pairs_hook=reject_duplicates)


def validate(registry, root, check_sources=True):
    fields(registry, ("schemaVersion", "skills"), "registry")
    if type(registry["schemaVersion"]) is not int or registry["schemaVersion"] != 1:
        raise ValueError("schemaVersion must be 1")
    if not isinstance(registry["skills"], list):
        raise ValueError("skills must be an array")

    released = {}
    current = set()
    for skill in registry["skills"]:
        fields(skill, ("id", "path", "latest", "versions"), "skill")
        skill_id, path = skill["id"], skill["path"]
        slug(skill_id, "id")
        slug(path, f"{skill_id} path")
        if skill_id != path or path in current:
            raise ValueError(f"{skill_id}: id must match a unique root directory")
        current.add(path)
        versions = skill["versions"]
        if not isinstance(versions, dict) or not versions:
            raise ValueError(f"{skill_id}: versions must be a nonempty object")
        version_key(skill["latest"])
        if skill["latest"] != max(versions, key=version_key):
            raise ValueError(f"{skill_id}: latest must be the highest listed version")

        for version, entry in versions.items():
            fields(entry, ("commit", "path"), f"{skill_id}@{version}")
            commit, historical_path = entry["commit"], entry["path"]
            slug(historical_path, f"{skill_id}@{version} path")
            if not isinstance(commit, str) or not SHA.fullmatch(commit):
                raise ValueError(f"{skill_id}@{version}: expected a full Git commit SHA")
            if check_sources:
                if git(root, "cat-file", "-t", commit).strip() != "commit":
                    raise ValueError(f"{skill_id}@{version}: SHA is not a commit")
                git(root, "merge-base", "--is-ancestor", commit, "HEAD")
                if git(root, "cat-file", "-t", f"{commit}:{historical_path}/SKILL.md").strip() != "blob":
                    raise ValueError(f"{skill_id}@{version}: SKILL.md is not a file")
            released[(skill_id, version)] = entry

    discovered = {
        path.name for path in root.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    }
    # Content lands before its immutable release is registered in a later PR.
    if current - discovered:
        raise ValueError(
            f"catalog and installer differ: registered skills absent from checkout="
            f"{sorted(current-discovered)}"
        )
    return released


def check_history(base, current):
    for key, entry in base.items():
        if current.get(key) != entry:
            raise ValueError(f"cannot remove or repoint released version {key[0]}@{key[1]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Base commit for immutable release history checks")
    args = parser.parse_args()
    try:
        current = validate(load((ROOT / "registry.json").read_text(encoding="utf-8")), ROOT)
        if args.base:
            if not SHA.fullmatch(args.base):
                raise ValueError("--base must be a full Git commit SHA")
            paths = git(ROOT, "ls-tree", "--name-only", args.base, "--", "registry.json")
            if paths.strip():
                old = load(git(ROOT, "show", f"{args.base}:registry.json"))
                base = {
                    (s["id"], v): entry
                    for s in old["skills"] for v, entry in s["versions"].items()
                }
                check_history(base, current)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Registry error: {exc}", file=sys.stderr)
        return 1
    print(f"Registry OK: {len(current)} pinned version(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
