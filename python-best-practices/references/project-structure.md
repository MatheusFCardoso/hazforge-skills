# Project structure

Keep a standalone script small. For a new installable package, prefer a src layout so tests exercise an installed import package. Verify that the built distribution contains needed modules and data. Preserve import paths, command names, and package data in existing projects.

```text
pyproject.toml
src/invoicing/__init__.py
src/invoicing/totals.py
src/invoicing/cli.py
tests/test_totals.py
```

For example, put a rounding rule used by a CLI and a batch job in totals.py. Let each caller load its inputs and pass amounts to the rule. The calculation can then be tested without a database connection or a command parser.

Group code by responsibilities that change together. When imports cycle, inspect which concern points the wrong way. Move a shared concept to its owner or pass an operation in at the boundary. Avoid growing a miscellaneous utilities module, hiding a cycle with local imports by default, or adding Clean Architecture, DDD, or hexagonal layers without a concrete need.

[PyPA guide to src and flat layouts](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
