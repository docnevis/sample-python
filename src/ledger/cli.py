from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from . import __version__
from .book import Ledger
from .csvio import export_file, import_file
from .models import Kind, LedgerError, Transaction, parse_date, parse_month
from .report import format_budget_report, format_monthly_summary, format_transactions
from .storage import default_path, load_ledger, save_ledger

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2


def _date_argument(value: str) -> date:
    try:
        return parse_date(value)
    except LedgerError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def _month_argument(value: str) -> tuple[int, int]:
    try:
        return parse_month(value)
    except LedgerError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def _current_month() -> tuple[int, int]:
    today = date.today()
    return today.year, today.month


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("-f", "--file", type=Path, default=None)
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    add = commands.add_parser("add")
    add.add_argument("amount")
    add.add_argument("category")
    add.add_argument("-d", "--description", default="")
    add.add_argument("--date", type=_date_argument, default=None)
    add.add_argument("--income", action="store_true")
    add.set_defaults(handler=command_add)

    remove = commands.add_parser("remove")
    remove.add_argument("transaction_id")
    remove.set_defaults(handler=command_remove)

    listing = commands.add_parser("list")
    listing.add_argument("--from", dest="start", type=_date_argument)
    listing.add_argument("--to", dest="end", type=_date_argument)
    listing.add_argument("-c", "--category")
    listing.add_argument("-k", "--kind", choices=[kind.value for kind in Kind])
    listing.add_argument("-n", "--max", type=int)
    listing.add_argument("-s", "--search", help="only transactions whose description contains this text")
    listing.set_defaults(handler=command_list)

    importing = commands.add_parser("import")
    importing.add_argument("csv_path", type=Path)
    importing.add_argument("--skip-invalid", action="store_true")
    importing.set_defaults(handler=command_import)

    exporting = commands.add_parser("export")
    exporting.add_argument("csv_path", type=Path)
    exporting.add_argument("--from", dest="start", type=_date_argument)
    exporting.add_argument("--to", dest="end", type=_date_argument)
    exporting.set_defaults(handler=command_export)

    balance = commands.add_parser("balance")
    balance.add_argument("--from", dest="start", type=_date_argument)
    balance.add_argument("--to", dest="end", type=_date_argument)
    balance.set_defaults(handler=command_balance)

    # The largest expenses, biggest first: where most of the money goes.
    top = commands.add_parser("top")
    top.add_argument("-n", "--count", type=int, default=3)
    top.set_defaults(handler=command_top)

    count = commands.add_parser("count")
    count.set_defaults(handler=command_count)

    months = commands.add_parser("months")
    months.set_defaults(handler=command_months)

    categories = commands.add_parser("categories")
    categories.add_argument("-i", "--income", action="store_true")
    categories.set_defaults(handler=command_categories)

    summary = commands.add_parser("summary")
    summary.add_argument("-m", "--month", type=_month_argument)
    summary.set_defaults(handler=command_summary)

    budget = commands.add_parser("budget")
    budget_commands = budget.add_subparsers(dest="budget_command", required=True, metavar="ACTION")

    budget_set = budget_commands.add_parser("set")
    budget_set.add_argument("category")
    budget_set.add_argument("limit")
    budget_set.set_defaults(handler=command_budget_set)

    budget_remove = budget_commands.add_parser("remove")
    budget_remove.add_argument("category")
    budget_remove.set_defaults(handler=command_budget_remove)

    budget_show = budget_commands.add_parser("show")
    budget_show.add_argument("-m", "--month", type=_month_argument)
    budget_show.set_defaults(handler=command_budget_show)

    return parser


def command_add(ledger: Ledger, args: argparse.Namespace) -> bool:
    transaction = ledger.add(
        Transaction(
            date=args.date or date.today(),
            amount=args.amount,
            category=args.category,
            description=args.description,
            kind=Kind.INCOME if args.income else Kind.EXPENSE,
        )
    )
    print(f"Added {transaction.kind.value} {transaction.id}: {transaction.amount} in {transaction.category}")
    return True


def command_remove(ledger: Ledger, args: argparse.Namespace) -> bool:
    transaction = ledger.remove(args.transaction_id)
    print(f"Removed {transaction.id} ({transaction.date.isoformat()}, {transaction.category}, {transaction.amount})")
    return True


def command_list(ledger: Ledger, args: argparse.Namespace) -> bool:
    kind = Kind(args.kind) if args.kind else None
    transactions = ledger.filter(args.start, args.end, args.category, kind)
    if args.search:
        needle = args.search.casefold()
        transactions = [t for t in transactions if needle in t.description.casefold()]
    if args.max is not None:
        transactions = transactions[-args.max :] if args.max > 0 else []
    print(format_transactions(transactions))
    return False


def command_import(ledger: Ledger, args: argparse.Namespace) -> bool:
    try:
        result = import_file(args.csv_path)
    except OSError as error:
        raise LedgerError(f"cannot read {args.csv_path}: {error.strerror}") from None

    for error in result.errors:
        print(f"{args.csv_path}: {error}", file=sys.stderr)
    if not result.ok and not args.skip_invalid:
        raise LedgerError(f"import aborted, {len(result.errors)} invalid row(s); use --skip-invalid to import the rest")

    added = ledger.extend(result.transactions)
    print(f"Imported {added} transaction(s) from {args.csv_path}")
    return added > 0


def command_export(ledger: Ledger, args: argparse.Namespace) -> bool:
    try:
        written = export_file(args.csv_path, ledger.filter(args.start, args.end))
    except OSError as error:
        raise LedgerError(f"cannot write {args.csv_path}: {error.strerror}") from None
    print(f"Exported {written} transaction(s) to {args.csv_path}")
    return False


def command_balance(ledger: Ledger, args: argparse.Namespace) -> bool:
    print(f"Balance: {ledger.balance(args.start, args.end)}")
    return False


def command_top(ledger: Ledger, args: argparse.Namespace) -> bool:
    expenses = sorted(ledger.filter(kind=Kind.EXPENSE), key=lambda t: t.amount, reverse=True)
    if not expenses:
        print("No expenses.")
    for transaction in expenses[: max(args.count, 0)]:
        print(f"{transaction.date.isoformat()}  {transaction.amount}  {transaction.category}")
    return False


def command_count(ledger: Ledger, args: argparse.Namespace) -> bool:
    print(f"{len(ledger)} transaction(s)")
    return False


def command_months(ledger: Ledger, args: argparse.Namespace) -> bool:
    counts: dict[str, int] = {}
    for transaction in ledger:
        month = transaction.date.strftime("%Y-%m")
        counts[month] = counts.get(month, 0) + 1
    if not counts:
        print("No transactions.")
    for month, count in sorted(counts.items()):
        print(f"{month}  {count} transaction(s)")
    return False


def command_categories(ledger: Ledger, args: argparse.Namespace) -> bool:
    kind = Kind.INCOME if args.income else Kind.EXPENSE
    totals = ledger.totals_by_category(kind=kind)
    if not totals:
        print("No income." if args.income else "No expenses.")
    for category, total in totals.items():
        print(f"{category}  {total}")
    return False


def command_summary(ledger: Ledger, args: argparse.Namespace) -> bool:
    year, month = args.month or _current_month()
    print(format_monthly_summary(ledger, year, month))
    return False


def command_budget_set(ledger: Ledger, args: argparse.Namespace) -> bool:
    budget = ledger.set_budget(args.category, args.limit)
    print(f"Budget for {budget.category} set to {budget.monthly_limit} per month")
    return True


def command_budget_remove(ledger: Ledger, args: argparse.Namespace) -> bool:
    budget = ledger.remove_budget(args.category)
    print(f"Budget for {budget.category} removed")
    return True


def command_budget_show(ledger: Ledger, args: argparse.Namespace) -> bool:
    year, month = args.month or _current_month()
    print(format_budget_report(ledger.budget_status(year, month), year, month))
    return False


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    path = args.file or default_path()

    try:
        ledger = load_ledger(path)
        if args.handler(ledger, args):
            save_ledger(ledger, path)
    except LedgerError as error:
        print(f"ledger: error: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
