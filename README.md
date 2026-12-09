# ledger

## Overview

ledger is a small command-line tool for tracking personal income and expenses. It is written in Python and uses only the standard library.

With it you can:

- record transactions (`add`) and delete them (`remove`)
- list transactions, filtered by date range, category or kind (`list`)
- set, remove and check monthly budgets for each category (`budget set`, `budget remove`, `budget show`)
- print the balance of transactions, optionally limited to a date range (`balance`)
- print a summary for one month (`summary`)
- print the number of transactions in the ledger (`count`)
- print the number of transactions recorded for each month (`months`)
- list the largest expenses (`top`)
- print totals by category for expenses, or for income (`categories`)
- import transactions from CSV files and export them to CSV (`import`, `export`)

All data is kept in one ledger file. Commands that change the ledger save the file when they finish. Commands that only read it, such as `list`, `summary`, `export` and `budget show`, leave the file unchanged.

## Installation

ledger needs Python 3.10 or newer. It has no third-party dependencies.

To install it with pip, run this from a checkout of the repository:

```sh
pip install .
```

This installs the `ledger` command. You can also run the tool as a module:

```sh
python -m ledger --version
```

## Quick start

Record one income and two expenses. Transactions count as expenses unless you pass `--income`. If you leave out `--date`, the transaction gets today's date.

```sh
ledger add 2500 salary --income -d "Monthly pay"
ledger add 42.80 groceries -d "Weekly shop"
ledger add 15 transport
```

Each `add` prints the new transaction's ID. You need this ID to delete the transaction later with `ledger remove <ID>`.

List your transactions. You can narrow the list with `--from`, `--to`, `-c/--category`, `-k/--kind` and `-n/--max`:

```sh
ledger list
ledger list -c groceries -n 5
```

Set a monthly budget for a category, then check how your spending compares:

```sh
ledger budget set groceries 300
ledger budget show
```

Show the summary for this month. To see another month, pass `-m/--month` (this also works with `budget show`):

```sh
ledger summary
```

By default, ledger reads and writes its data file at a standard location, which the storage module sets. To use a different file, pass `-f/--file` before the command:

```sh
ledger -f ~/finances/2024.ledger list
```

If a command fails, ledger prints `ledger: error: ...` to standard error and exits with status 1. Invalid command-line arguments make it exit with status 2.

## Commands

<!-- docnevis:begin id=readme-cli-command -->
- `add`
- `balance`
- `budget`
- `categories`
- `count`
- `export`
- `import`
- `list`
- `months`
- `remove`
- `set`
- `show`
- `summary`
- `top`
<!-- docnevis:end -->

## Further documentation

- [Command reference](docs/cli.rst): every command and option.
- [Data files](docs/data-files.rst): the ledger file and the CSV import/export format.
- [Contributing](docs/contributing.rst): how to work on ledger.
