---
module: src/
files: 8
source: e09ba81c279339d4
generated_by: DocNevis (claude-haiku-5-5)
---

# src/

## Purpose

Command-line personal ledger that records income and expense transactions and monthly category budgets in a JSON file, with CSV import/export and text reports. cli.py is the entry point; book.py holds the in-memory state.

## Key files

- `src/ledger/cli.py`: build_parser (argparse), one command_* handler per subcommand, and main(), which loads the ledger, runs the handler, saves if it returns True, and maps LedgerError to exit 1.
- `src/ledger/book.py`: Ledger: in-memory transactions and budgets, get/remove (raise TransactionNotFoundError), filtering, totals, and budget_status. Also DuplicateTransactionError, BudgetStatus, and month_bounds.
- `src/ledger/models.py`: Transaction and Budget frozen dataclasses with validation, to_dict/from_dict, Kind, LedgerError/ValidationError, and the parse_* and normalize_category helpers.
- `src/ledger/storage.py`: JSON persistence: FORMAT_VERSION, default_path (LEDGER_FILE or ~/.ledger.json), load_ledger, save_ledger (temp file then os.replace), ledger_to_dict/ledger_from_dict.
- `src/ledger/csvio.py`: CSV read/write: read_transactions, write_transactions, import_file, export_file, ImportResult, RowError. Header names are matched case-insensitively and blank rows are skipped. Only date, amount, and category are required; kind is inferred from sign when blank.
- `src/ledger/report.py`: Text rendering: format_transactions, format_monthly_summary, format_budget_report, format_money, progress_bar.
- `src/ledger/__init__.py`: Package exports and __version__ (read by cli.py).
- `src/ledger/__main__.py`: python -m ledger entry point that calls cli.main.

## Public surface

- CLI: ledger [-f FILE] [--version] COMMAND. Commands: add AMOUNT CATEGORY [-d/--description] [--date] [--income]; remove transaction_id; list [--from] [--to] [-c] [-k] [-n/--max] [-s/--search]; import csv_path [--skip-invalid]; export csv_path [--from] [--to]; balance [--from] [--to]; top [-n/--count] (default 3, expenses sorted by amount); count (total transaction count); months (transaction count per YYYY-MM); categories [-i/--income] (expense totals by category, or income totals with -i); summary [-m YYYY-MM]; budget set|remove|show [-m].
- Package exports (__init__.py): Ledger, Transaction, Budget, Kind, BudgetStatus, ImportResult, RowError, LedgerError, ValidationError, StorageError, DuplicateTransactionError, TransactionNotFoundError, load_ledger, save_ledger, read_transactions, write_transactions.
- Ledger methods: add, extend, get, remove, filter, categories, total, balance, totals_by_category, totals_by_month, budgets, set_budget, remove_budget, budget_status.
- storage: default_path, ledger_to_dict, ledger_from_dict, FORMAT_VERSION, DEFAULT_FILENAME, PATH_ENVIRONMENT_VARIABLE, ENCODING (utf-8 for reading and writing the JSON file).

## How it works

main() parses args, loads the JSON ledger from --file, the LEDGER_FILE env var, or ~/.ledger.json (a missing file yields an empty Ledger), and calls the handler. Handlers mutate the Ledger and return True to trigger save_ledger, which writes a temp file and renames it into place. Read-only handlers (list, top, count, months, categories, summary, export, balance, budget show) return False. Transaction and Budget validate and normalize their own fields in __post_init__, so the CLI and CSV paths share the same rules. Reports are pure functions over a Ledger or a list of BudgetStatus, and Ledger.__iter__ always yields transactions sorted by (date, id).

## Watch out for

- Amounts are Decimal; never use float for money. They are quantized to 0.01 with ROUND_HALF_UP and stored as strings in JSON.
- Persistence is driven only by the handler's return value. A new command that mutates the ledger but returns False silently discards its changes. import returns true only when at least one row was added.
- Amount sign rules differ by path. Transaction requires amount > 0 and Budget requires limit > 0. In CSV with a blank kind, a negative amount becomes an expense. With an explicit kind, a negative amount fails validation and is reported as a row error.
- Import is all-or-nothing unless --skip-invalid is given; row errors go to stderr. Import has no dedupe: re-importing the same CSV adds duplicates, since each gets a fresh id. Files are read as utf-8-sig, so a BOM is stripped.
- Transaction ids are uuid4().hex[:8], which is short. A duplicate id raises DuplicateTransactionError. When loading a file it is not wrapped in StorageError, because ledger_from_dict only wraps ValidationError, TypeError, and AttributeError. It is still a LedgerError, so main reports it.
- FORMAT_VERSION must equal 1 exactly. Any other value raises StorageError, so changing the schema needs a migration path.
- Categories are normalized (whitespace collapsed, lowercased) in Transaction, Budget, filter, and remove_budget. Compare against normalized strings. An empty category filter is treated as no filter.
- description is stripped in Transaction. list --search is a case-insensitive substring match on description, applied after the other filters. list -n/--max keeps only the last N matches; 0 or less shows none. top -n/--count uses max(count, 0), so a negative count shows none.
- total() with kind=None sums unsigned amounts across income and expense, while balance() is the signed net. totals_by_category and budget_status default to EXPENSE. Pick the correct one.
- set_budget silently overwrites an existing budget for the category. save_ledger writes via mkstemp, so the saved file ends up with 0600 permissions. main catches only LedgerError, so other OSErrors propagate as a traceback.
