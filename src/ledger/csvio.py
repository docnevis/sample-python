from __future__ import annotations

import csv
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import TextIO

from .models import Kind, Transaction, ValidationError, parse_amount

CSV_FIELDS = ("date", "amount", "category", "description", "kind")
REQUIRED_FIELDS = ("date", "amount", "category")


@dataclass(frozen=True)
class RowError:
    line: int
    message: str

    def __str__(self) -> str:
        return f"line {self.line}: {self.message}"


@dataclass
class ImportResult:
    transactions: list[Transaction] = field(default_factory=list)
    errors: list[RowError] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _resolve_kind_and_amount(raw_amount: str, raw_kind: str) -> tuple[Kind, str]:
    amount = parse_amount(raw_amount)
    if raw_kind.strip():
        return Kind.parse(raw_kind), str(amount)
    if amount < 0:
        return Kind.EXPENSE, str(-amount)
    return Kind.INCOME, str(amount)


def _row_to_transaction(row: dict[str, str]) -> Transaction:
    missing = [name for name in REQUIRED_FIELDS if not (row.get(name) or "").strip()]
    if missing:
        raise ValidationError(f"missing value for {', '.join(missing)}")
    kind, amount = _resolve_kind_and_amount(row["amount"], row.get("kind") or "")
    return Transaction(
        date=row["date"],
        amount=amount,
        category=row["category"],
        description=row.get("description") or "",
        kind=kind,
    )


def read_transactions(stream: TextIO) -> ImportResult:
    reader = csv.DictReader(stream)
    if reader.fieldnames is None:
        return ImportResult(errors=[RowError(1, "file is empty")])

    headers = {name.strip().lower() for name in reader.fieldnames}
    absent = [name for name in REQUIRED_FIELDS if name not in headers]
    if absent:
        return ImportResult(errors=[RowError(1, f"missing column(s): {', '.join(absent)}")])

    result = ImportResult()
    for row in reader:
        normalized = {(key or "").strip().lower(): (value or "") for key, value in row.items()}
        if not any(value.strip() for value in normalized.values()):
            continue
        try:
            result.transactions.append(_row_to_transaction(normalized))
        except ValidationError as error:
            result.errors.append(RowError(reader.line_num, str(error)))
    return result


def write_transactions(stream: TextIO, transactions: Iterable[Transaction]) -> int:
    writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    written = 0
    for transaction in transactions:
        writer.writerow(
            {
                "date": transaction.date.isoformat(),
                "amount": str(transaction.amount),
                "category": transaction.category,
                "description": transaction.description,
                "kind": transaction.kind.value,
            }
        )
        written += 1
    return written


def import_file(path: str | Path) -> ImportResult:
    with open(path, newline="", encoding="utf-8-sig") as stream:
        return read_transactions(stream)


def export_file(path: str | Path, transactions: Iterable[Transaction]) -> int:
    with open(path, "w", newline="", encoding="utf-8") as stream:
        return write_transactions(stream, transactions)
