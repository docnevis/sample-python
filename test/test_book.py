import unittest
from datetime import date
from decimal import Decimal

from ledger.book import DuplicateTransactionError, Ledger, TransactionNotFoundError, month_bounds
from ledger.models import Kind, LedgerError, Transaction


def make_ledger():
    return Ledger(
        [
            Transaction(id="t1", date=date(2026, 3, 1), amount="2500", category="salary", kind=Kind.INCOME),
            Transaction(id="t2", date=date(2026, 3, 2), amount="900", category="rent"),
            Transaction(id="t3", date=date(2026, 3, 5), amount="60.40", category="groceries"),
            Transaction(id="t4", date=date(2026, 3, 20), amount="45.10", category="groceries"),
            Transaction(id="t5", date=date(2026, 4, 2), amount="900", category="rent"),
        ]
    )


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.ledger = make_ledger()

    def test_iteration_is_chronological(self):
        self.assertEqual([t.id for t in self.ledger], ["t1", "t2", "t3", "t4", "t5"])
        self.assertEqual(len(self.ledger), 5)
        self.assertIn("t3", self.ledger)

    def test_add_rejects_duplicate_id(self):
        with self.assertRaises(DuplicateTransactionError):
            self.ledger.add(Transaction(id="t1", date=date(2026, 3, 1), amount="1", category="misc"))

    def test_remove(self):
        removed = self.ledger.remove("t2")
        self.assertEqual(removed.category, "rent")
        self.assertNotIn("t2", self.ledger)
        with self.assertRaises(TransactionNotFoundError):
            self.ledger.remove("t2")

    def test_filter(self):
        march_start, march_end = month_bounds(2026, 3)
        march = self.ledger.filter(march_start, march_end)
        self.assertEqual(len(march), 4)
        self.assertEqual([t.id for t in self.ledger.filter(category="Groceries")], ["t3", "t4"])
        self.assertEqual([t.id for t in self.ledger.filter(kind=Kind.INCOME)], ["t1"])

    def test_totals(self):
        start, end = month_bounds(2026, 3)
        self.assertEqual(self.ledger.total(start, end, Kind.EXPENSE), Decimal("1005.50"))
        self.assertEqual(self.ledger.balance(start, end), Decimal("1494.50"))
        self.assertEqual(
            self.ledger.totals_by_category(start, end),
            {"rent": Decimal("900.00"), "groceries": Decimal("105.50")},
        )
        self.assertEqual(
            self.ledger.totals_by_month(),
            {"2026-03": Decimal("1005.50"), "2026-04": Decimal("900.00")},
        )

    def test_categories(self):
        self.assertEqual(self.ledger.categories(), ["groceries", "rent", "salary"])


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.ledger = make_ledger()

    def test_budget_status(self):
        self.ledger.set_budget("Groceries", "100")
        self.ledger.set_budget("rent", "1000")
        statuses = {status.category: status for status in self.ledger.budget_status(2026, 3)}

        self.assertTrue(statuses["groceries"].is_over)
        self.assertEqual(statuses["groceries"].remaining, Decimal("-5.50"))
        self.assertFalse(statuses["rent"].is_over)
        self.assertAlmostEqual(statuses["rent"].usage, 0.9)

    def test_budget_without_spending(self):
        self.ledger.set_budget("travel", "300")
        (status,) = self.ledger.budget_status(2026, 3)
        self.assertEqual(status.spent, Decimal("0.00"))

    def test_remove_budget(self):
        self.ledger.set_budget("fun", "50")
        self.ledger.remove_budget("FUN")
        self.assertEqual(self.ledger.budgets, [])
        with self.assertRaises(LedgerError):
            self.ledger.remove_budget("fun")


if __name__ == "__main__":
    unittest.main()
