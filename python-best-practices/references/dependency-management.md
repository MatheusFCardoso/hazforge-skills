# Dependency management

Prefer pyproject.toml and an isolated virtual environment for a new project. Start with uv unless the project has another workflow. Follow existing Poetry, PDM, or pip conventions, including how CI creates its environment. Avoid introducing a second resolver or lockfile.

For example, in a new uv-managed application, place pytest in the development group. These commands change project or environment state and may download packages.

```sh
uv add --dev pytest
uv run --locked pytest
```

Declare direct runtime imports as production requirements. Keep test, lint, and build-only tools in the appropriate development group or build configuration. Optional runtime features may warrant extras. For deployed applications, commit the project's lockfile when supported and install from it in CI. For published libraries, express tested compatibility in package metadata so consumers can resolve compatible versions independently of the contributor lockfile.

Before adding a package, identify the missing capability, supported interpreters, and maintenance cost. Target the needed update, inspect transitive lockfile changes, and run affected tests. Avoid a full dependency refresh to fix a single issue.

[PyPA project metadata](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) and [uv dependency groups](https://docs.astral.sh/uv/concepts/projects/dependencies/)
