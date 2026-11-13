import unittest
from datetime import date
from decimal import Decimal

from ledger.models import (
    Budget,
    Kind,
    Transaction,
    ValidationError,
    normalize_category,
    parse_amount,
    parse_month,
)


class ParsingTests(unittest.TestCase):
    def test_parse_amount_rounds_to_cents(self):
        self.assertEqual(parse_amount("12.345"), Decimal("12.35"))
        self.assertEqual(parse_amount("1,200"), Decimal("1200.00"))
        self.assertEqual(parse_amount(0.1), Decimal("0.10"))

    def test_parse_amount_rejects_garbage(self):
        for value in ("abc", "", "NaN", "Infinity"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                parse_amount(value)

    def test_parse_month(self):
        self.assertEqual(parse_month("2026-03"), (2026, 3))
        with self.assertRaises(ValidationError):
            parse_month("2026-13")

    def test_normalize_category(self):
        self.assertEqual(normalize_category("  Eating   Out "), "eating out")
        with self.assertRaises(ValidationError):
            normalize_category("   ")

    def test_kind_parse(self):
        self.assertIs(Kind.parse(" Income "), Kind.INCOME)
        with self.assertRaises(ValidationError):
            Kind.parse("refund")


class TransactionTests(unittest.TestCase):
    def test_fields_are_normalized(self):
        transaction = Transaction(date="2026-01-15", amount="9.5", category=" Groceries ", description=" milk ")
        self.assertEqual(transaction.date, date(2026, 1, 15))
        self.assertEqual(transaction.amount, Decimal("9.50"))
        self.assertEqual(transaction.category, "groceries")
        self.assertEqual(transaction.description, "milk")
        self.assertIs(transaction.kind, Kind.EXPENSE)
        self.assertEqual(transaction.month, "2026-01")

    def test_signed_amount(self):
        expense = Transaction(date=date(2026, 1, 1), amount="10", category="rent")
        income = Transaction(date=date(2026, 1, 1), amount="10", category="salary", kind="income")
        self.assertEqual(expense.signed_amount, Decimal("-10.00"))
        self.assertEqual(income.signed_amount, Decimal("10.00"))

    def test_amount_must_be_positive(self):
        for amount in ("0", "-5"):
            with self.subTest(amount=amount), self.assertRaises(ValidationError):
                Transaction(date=date(2026, 1, 1), amount=amount, category="misc")

    def test_dict_round_trip(self):
        original = Transaction(date=date(2026, 2, 3), amount="42", category="books", description="novel")
        self.assertEqual(Transaction.from_dict(original.to_dict()), original)

    def test_from_dict_reports_missing_field(self):
        with self.assertRaisesRegex(ValidationError, "amount"):
            Transaction.from_dict({"id": "x", "date": "2026-01-01", "category": "misc"})


class BudgetTests(unittest.TestCase):
    def test_budget_normalizes(self):
        budget = Budget(category="Fun", monthly_limit="100")
        self.assertEqual(budget.category, "fun")
        self.assertEqual(budget.monthly_limit, Decimal("100.00"))

    def test_budget_limit_must_be_positive(self):
        with self.assertRaises(ValidationError):
            Budget(category="fun", monthly_limit="0")


if __name__ == "__main__":
    unittest.main()
