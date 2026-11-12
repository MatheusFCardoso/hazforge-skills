"""Install Hazforge skills into a Codex project or user directory."""

import argparse
import errno
from pathlib import Path
import shutil
import sys
import tempfile


def install_skill(source, skills_dir):
    destination = skills_dir / source.name
    if destination.exists() or destination.is_symlink():
        print(f"Already present: {destination}")
        return

    with tempfile.TemporaryDirectory(prefix=".hazforge-", dir=skills_dir) as staging:
        staged_skill = Path(staging) / source.name
        shutil.copytree(source, staged_skill, symlinks=True)
        try:
            staged_skill.rename(destination)
        except OSError as error:
            # Another installer may have finished while this one was copying.
            if error.errno not in (errno.EEXIST, errno.ENOTEMPTY):
                raise
            print(f"Already present: {destination}")
            return

    print(f"Installed: {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--list", action="store_true", help="list available skills")
    selection.add_argument("--skill", metavar="NAME", help="install a single skill")
    parser.add_argument(
        "--global", dest="user_scope", action="store_true", help="install for this user"
    )
    args = parser.parse_args()

    try:
        source_dir = Path(__file__).resolve().parent
        skills = {
            path.name: path
            for path in sorted(source_dir.iterdir())
            if path.is_dir() and (path / "SKILL.md").is_file()
        }
        if args.list:
            for name in skills:
                print(name)
            return 0

        if args.skill is not None and args.skill not in skills:
            parser.error(f"unknown skill {args.skill!r}. Use --list to see available skills.")
        if not skills:
            parser.error("no skills found in the Hazforge checkout")

        sources = [skills[args.skill]] if args.skill is not None else skills.values()
        root = Path.home() if args.user_scope else Path.cwd()
        skills_dir = root / ".agents" / "skills"
        skills_dir.mkdir(parents=True, exist_ok=True)
        for source in sources:
            install_skill(source, skills_dir)
    except (OSError, RuntimeError) as error:
        print(f"Installation failed: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
