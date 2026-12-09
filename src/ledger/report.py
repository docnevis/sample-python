from __future__ import annotations

import calendar
from collections.abc import Iterable, Sequence
from decimal import Decimal

from .book import BudgetStatus, Ledger, month_bounds
from .models import Kind, Transaction

BAR_WIDTH = 20
BAR_FILL = "#"
BAR_EMPTY = "."


def format_money(amount: Decimal) -> str:
    return f"{amount:,.2f}"


def progress_bar(fraction: float, width: int = BAR_WIDTH) -> str:
    clamped = min(max(fraction, 0.0), 1.0)
    filled = round(clamped * width)
    return BAR_FILL * filled + BAR_EMPTY * (width - filled)


def _render_table(headers: Sequence[str], rows: Sequence[Sequence[str]], right_aligned: set[int]) -> str:
    widths = [len(header) for header in headers]
    for row in rows:
        widths = [max(width, len(cell)) for width, cell in zip(widths, row)]

    def render(cells: Sequence[str]) -> str:
        parts = [
            cell.rjust(width) if index in right_aligned else cell.ljust(width)
            for index, (cell, width) in enumerate(zip(cells, widths))
        ]
        return "  ".join(parts).rstrip()

    separator = "  ".join("-" * width for width in widths)
    return "\n".join([render(headers), separator, *(render(row) for row in rows)])


def format_transactions(transactions: Iterable[Transaction]) -> str:
    rows = [
        (
            transaction.id,
            transaction.date.isoformat(),
            transaction.category,
            format_money(transaction.signed_amount),
            transaction.description,
        )
        for transaction in transactions
    ]
    if not rows:
        return "No transactions."
    return _render_table(("ID", "DATE", "CATEGORY", "AMOUNT", "DESCRIPTION"), rows, right_aligned={3})


def format_monthly_summary(ledger: Ledger, year: int, month: int) -> str:
    start, end = month_bounds(year, month)
    income = ledger.total(start, end, Kind.INCOME)
    expenses = ledger.total(start, end, Kind.EXPENSE)
    by_category = ledger.totals_by_category(start, end, Kind.EXPENSE)

    title = f"Summary for {calendar.month_name[month]} {year}"
    lines = [
        title,
        "=" * len(title),
        f"Income:   {format_money(income):>12}",
        f"Expenses: {format_money(expenses):>12}",
        f"Net:      {format_money(income - expenses):>12}",
    ]

    if by_category:
        rows = [
            (
                category,
                format_money(amount),
                f"{float(amount / expenses):.0%}",
                progress_bar(float(amount / expenses)),
            )
            for category, amount in by_category.items()
        ]
        lines += ["", _render_table(("CATEGORY", "SPENT", "SHARE", ""), rows, right_aligned={1, 2})]
    else:
        lines += ["", "No expenses recorded."]
    return "\n".join(lines)


def format_budget_report(statuses: Sequence[BudgetStatus], year: int, month: int) -> str:
    title = f"Budgets for {calendar.month_name[month]} {year}"
    if not statuses:
        return f"{title}\n\nNo budgets set."

    rows = [
        (
            status.category,
            format_money(status.limit),
            format_money(status.spent),
            format_money(status.remaining),
            progress_bar(status.usage),
            "OVER" if status.is_over else "",
        )
        for status in statuses
    ]
    table = _render_table(("CATEGORY", "LIMIT", "SPENT", "LEFT", "", ""), rows, right_aligned={1, 2, 3})
    over_count = sum(1 for status in statuses if status.is_over)
    footer = f"{over_count} of {len(statuses)} budget(s) exceeded." if over_count else "All budgets on track."
    return "\n".join([title, "=" * len(title), table, "", footer])
