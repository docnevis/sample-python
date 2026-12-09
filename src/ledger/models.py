from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from enum import Enum
from typing import Any

AMOUNT_QUANTUM = Decimal("0.01")
_WHITESPACE = re.compile(r"\s+")


class LedgerError(Exception):
    pass


class ValidationError(LedgerError):
    pass


class Kind(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"

    @classmethod
    def parse(cls, value: str | Kind) -> Kind:
        if isinstance(value, Kind):
            return value
        try:
            return cls(value.strip().lower())
        except ValueError:
            choices = ", ".join(kind.value for kind in cls)
            raise ValidationError(f"unknown kind {value!r}, expected one of: {choices}") from None


def parse_amount(value: str | int | float | Decimal) -> Decimal:
    if isinstance(value, float):
        value = repr(value)
    try:
        amount = Decimal(str(value).strip().replace(",", ""))
    except InvalidOperation:
        raise ValidationError(f"invalid amount {value!r}") from None
    if not amount.is_finite():
        raise ValidationError(f"invalid amount {value!r}")
    return amount.quantize(AMOUNT_QUANTUM, rounding=ROUND_HALF_UP)


def parse_date(value: str | date) -> date:
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise ValidationError(f"invalid date {value!r}, expected YYYY-MM-DD") from None


def parse_month(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d{4})-(\d{2})", value.strip())
    if not match or not 1 <= int(match.group(2)) <= 12:
        raise ValidationError(f"invalid month {value!r}, expected YYYY-MM")
    return int(match.group(1)), int(match.group(2))


def normalize_category(name: str) -> str:
    normalized = _WHITESPACE.sub(" ", name).strip().lower()
    if not normalized:
        raise ValidationError("category must not be empty")
    return normalized


def new_transaction_id() -> str:
    return uuid.uuid4().hex[:8]


@dataclass(frozen=True)
class Transaction:
    date: date
    amount: Decimal
    category: str
    description: str = ""
    kind: Kind = Kind.EXPENSE
    id: str = field(default_factory=new_transaction_id)

    def __post_init__(self) -> None:
        amount = parse_amount(self.amount)
        if amount <= 0:
            raise ValidationError(f"amount must be positive, got {amount}")
        object.__setattr__(self, "date", parse_date(self.date))
        object.__setattr__(self, "amount", amount)
        object.__setattr__(self, "category", normalize_category(self.category))
        object.__setattr__(self, "description", self.description.strip())
        object.__setattr__(self, "kind", Kind.parse(self.kind))

    @property
    def signed_amount(self) -> Decimal:
        return self.amount if self.kind is Kind.INCOME else -self.amount

    @property
    def month(self) -> str:
        return f"{self.date.year:04d}-{self.date.month:02d}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "date": self.date.isoformat(),
            "amount": str(self.amount),
            "category": self.category,
            "description": self.description,
            "kind": self.kind.value,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Transaction:
        try:
            return cls(
                id=str(data["id"]),
                date=data["date"],
                amount=data["amount"],
                category=data["category"],
                description=data.get("description", ""),
                kind=data.get("kind", Kind.EXPENSE.value),
            )
        except KeyError as missing:
            raise ValidationError(f"transaction is missing field {missing.args[0]!r}") from None


@dataclass(frozen=True)
class Budget:
    category: str
    monthly_limit: Decimal

    def __post_init__(self) -> None:
        limit = parse_amount(self.monthly_limit)
        if limit <= 0:
            raise ValidationError(f"budget limit must be positive, got {limit}")
        object.__setattr__(self, "category", normalize_category(self.category))
        object.__setattr__(self, "monthly_limit", limit)

    def to_dict(self) -> dict[str, str]:
        return {"category": self.category, "monthly_limit": str(self.monthly_limit)}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Budget:
        try:
            return cls(category=data["category"], monthly_limit=data["monthly_limit"])
        except KeyError as missing:
            raise ValidationError(f"budget is missing field {missing.args[0]!r}") from None
