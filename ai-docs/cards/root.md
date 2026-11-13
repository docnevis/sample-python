---
module: ./
files: 2
source: 3d9d5fa3eea9cb9c
generated_by: DocNevis (claude-haiku-5-5)
---

# ./

## Purpose

Packaging and repo-hygiene config for the `ledger` Python package (src layout, version 0.1.0). It defines the build backend, the `ledger` console command, and which generated files git ignores.

## Key files

- `pyproject.toml`: Build config: setuptools build backend, project metadata (name `ledger`, version 0.1.0, requires-python >=3.10), no runtime dependencies, package discovery under `src`, and the `ledger` console script pointing to `ledger.cli:main`.
- `.gitignore`: Ignores Python bytecode, virtualenvs, build/dist output, egg-info, pytest cache, and DocNevis's `.docnevis/cache/` directory. The rest of `.docnevis/` is meant to be committed.

## Public surface

- `ledger` console command, installed from the entry point `ledger.cli:main`
- Installable distribution named `ledger` version 0.1.0, with packages discovered under `src/`

## How it works

The package is built with setuptools (>=68) through the `setuptools.build_meta` backend. Setuptools finds importable packages under `src/`, so the code lives in `src/ledger/`. Installing the package creates a `ledger` executable that calls `main()` from `ledger/cli.py`. The project declares no runtime dependencies, and `.gitignore` keeps build and cache artifacts out of version control.

## Watch out for

- The `ledger.cli:main` entry point must exist at `src/ledger/cli.py` with a callable `main`. Neither file is part of this module's input, so check them directly. Renaming the module or `main` breaks the installed command.
- `dependencies = []` means the package must only import the standard library. Adding a third-party import without updating `dependencies` will fail for installed users.
- `requires-python = ">=3.10"` limits syntax and stdlib APIs to Python 3.10+.
- Only `.docnevis/cache/` is ignored. Other `.docnevis/` files are committed on purpose, so don't add them to `.gitignore`.
- Changing the `version` field here is the only place the package version is set in this module.
