from __future__ import annotations

import calendar
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .models import Budget, Kind, LedgerError, Transaction, normalize_category, parse_amount

ZERO = Decimal("0.00")


class TransactionNotFoundError(LedgerError):
    pass


class DuplicateTransactionError(LedgerError):
    pass


def month_bounds(year: int, month: int) -> tuple[date, date]:
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


@dataclass(frozen=True)
class BudgetStatus:
    category: str
    limit: Decimal
    spent: Decimal

    @property
    def remaining(self) -> Decimal:
        return self.limit - self.spent

    @property
    def usage(self) -> float:
        return float(self.spent / self.limit)

    @property
    def is_over(self) -> bool:
        return self.spent > self.limit


class Ledger:
    def __init__(
        self,
        transactions: Iterable[Transaction] = (),
        budgets: Iterable[Budget] = (),
    ) -> None:
        self._transactions: dict[str, Transaction] = {}
        self._budgets: dict[str, Budget] = {}
        for transaction in transactions:
            self.add(transaction)
        for budget in budgets:
            self._budgets[budget.category] = budget

    def __len__(self) -> int:
        return len(self._transactions)

    def __iter__(self) -> Iterator[Transaction]:
        return iter(sorted(self._transactions.values(), key=lambda t: (t.date, t.id)))

    def __contains__(self, transaction_id: object) -> bool:
        return transaction_id in self._transactions

    def add(self, transaction: Transaction) -> Transaction:
        if transaction.id in self._transactions:
            raise DuplicateTransactionError(f"transaction {transaction.id} already exists")
        self._transactions[transaction.id] = transaction
        return transaction

    def extend(self, transactions: Iterable[Transaction]) -> int:
        added = 0
        for transaction in transactions:
            self.add(transaction)
            added += 1
        return added

    def get(self, transaction_id: str) -> Transaction:
        try:
            return self._transactions[transaction_id]
        except KeyError:
            raise TransactionNotFoundError(f"no transaction with id {transaction_id}") from None

    def remove(self, transaction_id: str) -> Transaction:
        transaction = self.get(transaction_id)
        del self._transactions[transaction_id]
        return transaction

    def filter(
        self,
        start: date | None = None,
        end: date | None = None,
        category: str | None = None,
        kind: Kind | None = None,
    ) -> list[Transaction]:
        wanted_category = normalize_category(category) if category else None
        return [
            transaction
            for transaction in self
            if (start is None or transaction.date >= start)
            and (end is None or transaction.date <= end)
            and (wanted_category is None or transaction.category == wanted_category)
            and (kind is None or transaction.kind is kind)
        ]

    def categories(self) -> list[str]:
        return sorted({transaction.category for transaction in self._transactions.values()})

    def total(self, start: date | None = None, end: date | None = None, kind: Kind | None = None) -> Decimal:
        return sum((t.amount for t in self.filter(start, end, kind=kind)), ZERO)

    def balance(self, start: date | None = None, end: date | None = None) -> Decimal:
        return sum((t.signed_amount for t in self.filter(start, end)), ZERO)

    def totals_by_category(
        self,
        start: date | None = None,
        end: date | None = None,
        kind: Kind = Kind.EXPENSE,
    ) -> dict[str, Decimal]:
        totals: dict[str, Decimal] = defaultdict(lambda: ZERO)
        for transaction in self.filter(start, end, kind=kind):
            totals[transaction.category] += transaction.amount
        return dict(sorted(totals.items(), key=lambda item: (-item[1], item[0])))

    def totals_by_month(self, kind: Kind = Kind.EXPENSE) -> dict[str, Decimal]:
        totals: dict[str, Decimal] = defaultdict(lambda: ZERO)
        for transaction in self.filter(kind=kind):
            totals[transaction.month] += transaction.amount
        return dict(sorted(totals.items()))

    @property
    def budgets(self) -> list[Budget]:
        return sorted(self._budgets.values(), key=lambda budget: budget.category)

    def set_budget(self, category: str, monthly_limit: Decimal | str) -> Budget:
        budget = Budget(category=category, monthly_limit=parse_amount(monthly_limit))
        self._budgets[budget.category] = budget
        return budget

    def remove_budget(self, category: str) -> Budget:
        key = normalize_category(category)
        try:
            return self._budgets.pop(key)
        except KeyError:
            raise LedgerError(f"no budget set for category {key!r}") from None

    def budget_status(self, year: int, month: int) -> list[BudgetStatus]:
        start, end = month_bounds(year, month)
        spending = self.totals_by_category(start, end, Kind.EXPENSE)
        return [
            BudgetStatus(
                category=budget.category,
                limit=budget.monthly_limit,
                spent=spending.get(budget.category, ZERO),
            )
            for budget in self.budgets
        ]
