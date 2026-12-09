# AGENTS.md

Guidance for AI coding agents working in this repository. Sections between `docnevis`
markers are generated from the code by DocNevis and updated when the code changes; edit
the text outside them freely.

## Overview

<!-- docnevis:begin id=agents-overview source=f6228463df015680 -->
ledger is a small command-line tool for tracking personal income and expenses, written in Python (3.10+) using only the standard library. It provides subcommands to `add` and `remove` transactions, `list` them with filters, manage monthly category budgets (`budget set`, `budget remove`, `budget show`), print the `balance` of transactions (optionally limited to a date range), print a monthly `summary`, print the number of transactions in the ledger (`count`), print the number of transactions per month (`months`), list the largest expenses (`top`), print totals by category for expenses or income (`categories`), and `import`/`export` transactions as CSV. All data lives in a single ledger file; commands that change it save on completion, while read-only commands leave it untouched. The package is under `src/` and exposes the `ledger` script via `ledger.cli:main`. The code defines `Transaction` and `Budget` data models, report formatters such as `format_transactions`, `format_monthly_summary` and `format_budget_report`, and storage settings like `DEFAULT_FILENAME`, `FORMAT_VERSION` and `PATH_ENVIRONMENT_VARIABLE`. Further docs are in `docs/cli.rst`, `docs/data-files.rst` and `docs/contributing.rst`, and a CI workflow checks documentation with docnevis, reporting on pull requests and opening doc-fix pull requests on pushes to `main`.
<!-- docnevis:end -->

## Commands

<!-- docnevis:begin id=agents-commands source=f6228463df015680 -->
- `pip install .`: Install the ledger command
- `python -m ledger --version`: Run as a module
- `ledger add 2500 salary --income -d "Monthly pay"`: Record an income
- `ledger add 42.80 groceries -d "Weekly shop"`: Record an expense
- `ledger list`: List transactions
- `ledger list -c groceries -n 5`: List filtered transactions
- `ledger budget set groceries 300`: Set a category budget
- `ledger budget show`: Check budgets
- `ledger summary`: Show monthly summary
- `ledger -f ~/finances/2024.ledger list`: Use a different ledger file
<!-- docnevis:end -->

## Layout

<!-- docnevis:begin id=agents-layout -->
- `./` (2 files, top level): Packaging and repo-hygiene config for the `ledger` Python package (src layout, version 0.1.0). ([card](ai-docs/cards/root.md))
- `.github/` (2 files): Defines the GitHub Actions workflow "Docs" that runs the docnevis action on pull requests and pushes to main. ([card](ai-docs/cards/github.md))
- `src/` (8 files): Command-line personal ledger that records income and expense transactions and monthly category budgets in a JSON file, with CSV import/export and text reports. ([card](ai-docs/cards/src.md))
- `test/` (4 files): Unit tests for the `ledger` package, covering models parsing, the Ledger and budget logic, CSV read/write, and the CLI end to end. ([card](ai-docs/cards/test.md))
<!-- docnevis:end -->

## What the code defines

<!-- docnevis:begin id=agents-facts -->
- **cli_command** (14): A subcommand of the `ledger` command-line tool, e.g. a subparser added via argparse add_parser or a dispatched command name in the CLI entry point. Documented in `README.md`, `docs/cli.rst`.
  `add`, `balance`, `budget`, `categories`, `count`, `export`, `import`, `list`, `months`, `remove`, `set`, `show`, `summary`, `top`
- **cli_flag** (19): A command-line option or positional argument defined via add_argument for the ledger CLI or one of its subcommands. Documented in `README.md`, `docs/cli.rst`, `docs/data-files.rst`.
  `--category`, `--count`, `--date`, `--description`, `--file`, `--from`, `--income`, `--kind`, `--max`, `--month`, `--search`, `--skip-invalid`, `--to`, `--version`, `amount`, `category`, `csv_path`, `limit`, `transaction_id`
- **data_model** (2): A public data class or model class (e.g. a dataclass or class representing a transaction, account, or entry) and its fields. Documented in `docs/data-files.rst`, `docs/contributing.rst`.
  `Budget`, `Transaction`
- **csv_column** (5): A column name expected or produced when importing or exporting ledger data as CSV, such as entries in a header list or DictReader/DictWriter fieldnames. Documented in `docs/cli.rst`, `docs/data-files.rst`.
  `amount`, `category`, `date`, `description`, `kind`
- **report_type** (3): A report the ledger can generate (e.g. balance or summary), defined as a public report function or class. Documented in `docs/cli.rst`, `docs/contributing.rst`.
  `format_budget_report`, `format_monthly_summary`, `format_transactions`
- **storage_setting** (4): A storage-related setting such as a default data file path, file format, or environment variable read when loading or saving the ledger. Documented in `docs/data-files.rst`.
  `DEFAULT_FILENAME`, `ENCODING`, `FORMAT_VERSION`, `PATH_ENVIRONMENT_VARIABLE`
<!-- docnevis:end -->

## Documentation

<!-- docnevis:begin id=agents-docs -->
- [ledger](README.md)
- [Command-line reference](docs/cli.rst)
- [Contributing](docs/contributing.rst)
- [Data storage and CSV format](docs/data-files.rst)
<!-- docnevis:end -->

## Working with the docs

<!-- docnevis:begin id=agents-rules -->
- Sections between `docnevis:begin` and `docnevis:end` markers, in these docs and in
  this file, are generated. Change the code or `.docnevis.yml`, not the generated text.
- After changing code, run `docnevis check` to see which docs it made outdated, and
  `docnevis run --mode write` to update them.
- `.docnevis/decisions.json` records parts of the docs reviewed as "no change needed".
<!-- docnevis:end -->
