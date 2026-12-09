---
module: test/
files: 4
source: 9b362352382004c9
generated_by: DocNevis (claude-haiku-5-5)
---

# test/

## Purpose

Unit tests for the `ledger` package, covering models parsing, the Ledger and budget logic, CSV read/write, and the CLI end to end. Nothing outside this directory imports from it.

## Key files

- `test/test_models.py`: Parsing and validation: parse_amount, parse_month, normalize_category, Kind.parse, Transaction and Budget normalization, signed_amount, month, dict round-trip, and the from_dict missing-field error.
- `test/test_book.py`: Ledger behavior: chronological iteration, len and in, duplicate ids, remove, filter, totals, totals_by_category, totals_by_month, categories, budget_status, set_budget and remove_budget.
- `test/test_csvio.py`: read_transactions and write_transactions: explicit kind column, sign-based kind, case-insensitive headers, categories lowercased on read, row error collection with line numbers, blank-line skipping, missing columns, empty file, round trip. write_transactions is checked to return the row count.
- `test/test_cli.py`: Runs main() against a temp --file path, capturing stdout and stderr. Covers add, list, remove, list --search, balance (including --to), import (with and without --skip-invalid), summary, budget, export, top, months, count, and corrupt data files. It also covers the categories command, including the --income option.

## Public surface

- None. Tests are not imported by other code.
- Modules exercised: ledger.book (Ledger, month_bounds, DuplicateTransactionError, TransactionNotFoundError), ledger.models (Kind, Transaction, Budget, LedgerError, ValidationError, parse_amount, parse_month, normalize_category), ledger.csvio (read_transactions, write_transactions), ledger.cli (main, EXIT_OK, EXIT_ERROR), ledger.storage (load_ledger).

## How it works

Each file is a unittest.TestCase module with a `__main__` runner. test_book builds a fixed five-transaction ledger in make_ledger() and checks queries against it. test_models and test_csvio test pure functions directly. test_cli creates a TemporaryDirectory, passes `--file` pointing at ledger.json inside it, and redirects stdout and stderr to StringIO. Assertions then check the exit code, printed text, and the file contents produced by load_ledger. CLI tests also add transactions through the command itself and read them back from the file.

## Watch out for

- CLI tests assert on exact user-facing strings: `invalid amount`, `line 3`, `missing column(s): amount`, `unsupported ledger format version`, `Added expense`, `Imported 3`, `Imported 1`, `Balance: 1487.70`, `Balance: -12.30`, `OVER`, `1 of 1 budget(s) exceeded.`, `Summary for August 2026`, `1,549.25`, `No expenses.`, `No transactions.`, `0 transaction(s)`, `2 transaction(s)`. Changing these messages breaks tests.
- test_csvio also pins the CSV error text `line 1: missing column(s): amount`, so the error format for missing columns must stay as it is.
- Export format is pinned: header `date,amount,category,description,kind` and amounts written with two decimals (`5.00`). Changing either breaks test_export_writes_csv.
- Failed add or import must not create the data file. test_cli checks `data_file.exists()` is False after errors, so the save must happen only on success.
- Categories are normalized to lowercase with collapsed whitespace (`Eating   Out` becomes `eating out`). This applies to CSV input too (`Coffee` in a CSV becomes `coffee`). Budget names, remove_budget lookups, and Ledger.filter category matches are case-insensitive. Kind.parse ignores case and surrounding spaces. Tests compare against lowercase strings.
- Amounts are Decimal quantized to cents. Floats are accepted (0.1 becomes 0.10), comma thousands separators are accepted (`1,200` becomes 1200.00), and `12.345` rounds to 12.35. Amounts must be positive; `0` and `-5` are rejected, and NaN/Infinity are rejected. Sign is not stored, so expenses are stored positive.
- Budget monthly_limit must be positive; Budget(monthly_limit='0') raises ValidationError, and tests depend on it.
- Removing an unknown transaction id raises TransactionNotFoundError, and remove_budget on an unknown name raises LedgerError. Tests depend on both.
- Transaction accepts string values for date (`2026-01-15`) and kind (`income`), and tests depend on that coercion.
- Budget `usage` is a float (checked with assertAlmostEqual), while spent, remaining, and totals are Decimal. Equality checks on money values need Decimal('x.xx') with the exact scale.
- With no kind column, the sign of the amount decides kind: negative means expense, positive means income. With a kind column, that column wins.
- make_ledger() passes explicit ids (t1..t5). The csvio round-trip test omits id, and CLI-added transactions get generated ids that are read back, so ids must be optional or generated.
