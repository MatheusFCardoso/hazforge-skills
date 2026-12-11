import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.validate_registry import check_history, load, validate


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        folder = self.root / "example-skill"
        folder.mkdir()
        (folder / "SKILL.md").touch()
        self.entry = {"commit": "a" * 40, "path": "example-skill"}
        self.skill = {
            "id": "example-skill", "path": "example-skill", "latest": "0.1.0",
            "versions": {"0.1.0": dict(self.entry)},
        }
        self.value = {"schemaVersion": 1, "skills": [self.skill]}

    def validate(self):
        return validate(self.value, self.root, check_sources=False)

    def test_catalog_passes(self):
        self.assertEqual(self.validate(), {("example-skill", "0.1.0"): self.entry})

    def test_new_version_preserves_old_release(self):
        base = copy.deepcopy(self.validate())
        self.skill["versions"]["0.10.0"] = {**self.entry, "commit": "b" * 40}
        self.skill["latest"] = "0.10.0"
        check_history(base, self.validate())

    def test_repointing_or_removing_release_fails(self):
        base = self.validate()
        for change in ({}, {("example-skill", "0.1.0"): {**self.entry, "commit": "b" * 40}}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "repoint"):
                check_history(base, change)

    def test_latest_must_match_highest_version(self):
        self.skill["versions"]["0.10.0"] = self.entry
        with self.assertRaisesRegex(ValueError, "latest"):
            self.validate()

    def test_invalid_semver_fails(self):
        self.skill["versions"]["00.2.0"] = self.entry
        with self.assertRaisesRegex(ValueError, "SemVer"):
            self.validate()

    def test_mutable_ref_fails(self):
        self.skill["versions"]["0.1.0"]["commit"] = "main"
        with self.assertRaisesRegex(ValueError, "Git commit SHA"):
            self.validate()

    def test_undiscovered_path_fails(self):
        (self.root / "example-skill" / "SKILL.md").unlink()
        with self.assertRaisesRegex(ValueError, "installer differ"):
            self.validate()

    def test_unreleased_content_can_land_before_its_catalog_entry(self):
        folder = self.root / "unreleased-skill"
        folder.mkdir()
        (folder / "SKILL.md").write_text("# Unreleased content\n")
        self.assertEqual(self.validate(), {("example-skill", "0.1.0"): self.entry})

    def test_duplicate_json_key_fails(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            load('{"versions": {}, "versions": {}}')

    def test_skills_have_independent_versions(self):
        (self.root / "another-skill").mkdir()
        (self.root / "another-skill" / "SKILL.md").touch()
        self.value["skills"].append({
            "id": "another-skill", "path": "another-skill", "latest": "2.3.4",
            "versions": {"2.3.4": {**self.entry, "path": "another-skill"}},
        })
        self.assertEqual(len(self.validate()), 2)
        self.assertEqual(self.value["schemaVersion"], 1)

    def test_numeric_version_order(self):
        self.skill["versions"]["0.9.0"] = self.entry
        self.skill["versions"]["0.10.0"] = self.entry
        self.skill["latest"] = "0.10.0"
        self.validate()

    def test_prerelease_and_unsafe_paths_fail(self):
        for version in ("1.0.0-rc.1", "1.0.0+build", "v1.0.0"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                self.skill["latest"] = version
                self.validate()
        self.skill["latest"] = "0.1.0"
        for path in ("../example-skill", "/example-skill", "nested/example-skill"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.skill["versions"]["0.1.0"]["path"] = path
                self.validate()


class RegistryGitTests(unittest.TestCase):
    """Exercise the same validator command used by CI against real Git history."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git("init", "--quiet")
        (self.root / "scripts").mkdir()
        shutil.copyfile(
            Path(__file__).resolve().parents[1] / "scripts/validate_registry.py",
            self.root / "scripts/validate_registry.py",
        )
        for name in ("example-skill", "another-skill"):
            (self.root / name).mkdir()
            (self.root / name / "SKILL.md").write_text(f"# {name}\n")
        self.source = self.commit("Initial skill content")
        self.entry = {"commit": self.source, "path": "example-skill"}
        self.skill = {
            "id": "example-skill", "path": "example-skill", "latest": "0.1.0",
            "versions": {"0.1.0": dict(self.entry)},
        }
        self.value = {"schemaVersion": 1, "skills": [self.skill, {
            "id": "another-skill", "path": "another-skill", "latest": "1.0.0",
            "versions": {"1.0.0": {**self.entry, "path": "another-skill"}},
        }]}
        self.write_registry()
        self.base = self.commit("Register initial releases")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.root, text=True, capture_output=True, check=True
        ).stdout.strip()

    def commit(self, message):
        self.git("add", ".")
        self.git("-c", "user.name=Registry Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", message)
        return self.git("rev-parse", "HEAD")

    def write_registry(self):
        (self.root / "registry.json").write_text(json.dumps(self.value), encoding="utf-8")

    def run_validator(self, base=None):
        self.write_registry()
        return subprocess.run(
            [sys.executable, "scripts/validate_registry.py", "--base", base or self.base],
            cwd=self.root, text=True, capture_output=True, check=False,
        )

    def test_initial_catalog_and_unchanged_history_pass(self):
        for base in (self.source, self.base):
            with self.subTest(base=base):
                result = self.run_validator(base)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_new_release_passes_without_changing_other_skill(self):
        (self.root / "example-skill" / "SKILL.md").write_text("# Updated skill\n")
        source = self.commit("Update skill content")
        self.skill["versions"]["0.2.0"] = {**self.entry, "commit": source}
        self.skill["latest"] = "0.2.0"
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_history_rejects_repointing_commit_or_path(self):
        for entry in ({**self.entry, "commit": self.base},
                      {**self.entry, "path": "another-skill"}):
            with self.subTest(entry=entry):
                self.skill["versions"]["0.1.0"] = entry
                result = self.run_validator()
                self.assertEqual(result.returncode, 1)
                self.assertIn("cannot remove or repoint", result.stderr)

    def test_history_rejects_removing_version_or_entire_skill(self):
        self.skill["versions"] = {"0.2.0": self.entry}
        self.skill["latest"] = "0.2.0"
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("cannot remove or repoint", result.stderr)
        self.value["skills"].remove(self.skill)
        shutil.rmtree(self.root / "example-skill")
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("cannot remove or repoint", result.stderr)

    def test_invalid_git_sources_fail(self):
        blob = self.git("rev-parse", f"{self.source}:example-skill/SKILL.md")
        # commit-tree creates an object outside HEAD's ancestry without moving HEAD.
        tree = self.git("rev-parse", f"{self.source}^{{tree}}")
        unrelated = self.git(
            "-c", "user.name=Registry Test", "-c", "user.email=test@example.invalid",
            "commit-tree", tree, "-m", "Unrelated source",
        )
        for entry in ({**self.entry, "commit": "0" * 40},
                      {**self.entry, "commit": blob},
                      {**self.entry, "commit": unrelated},
                      {**self.entry, "path": "missing-skill"}):
            with self.subTest(entry=entry):
                self.skill["versions"]["0.1.0"] = entry
                result = self.run_validator()
                self.assertEqual(result.returncode, 1)
                self.assertIn("Registry error:", result.stderr)


if __name__ == "__main__":
    unittest.main()
