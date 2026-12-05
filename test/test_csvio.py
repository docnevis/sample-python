import io
import unittest
from datetime import date
from decimal import Decimal

from ledger.csvio import read_transactions, write_transactions
from ledger.models import Kind, Transaction


class ReadTransactionsTests(unittest.TestCase):
    def test_reads_explicit_kind(self):
        stream = io.StringIO(
            "date,amount,category,description,kind\n"
            "2026-05-01,12.50,Coffee,beans,expense\n"
            "2026-05-02,100,Gifts,birthday,income\n"
        )
        result = read_transactions(stream)
        self.assertTrue(result.ok)
        self.assertEqual([t.kind for t in result.transactions], [Kind.EXPENSE, Kind.INCOME])
        self.assertEqual(result.transactions[0].category, "coffee")

    def test_sign_decides_kind_when_column_missing(self):
        stream = io.StringIO("Date,Amount,Category\n2026-05-01,-30,fuel\n2026-05-03,1500,salary\n")
        result = read_transactions(stream)
        self.assertTrue(result.ok)
        fuel, salary = result.transactions
        self.assertEqual((fuel.kind, fuel.amount), (Kind.EXPENSE, Decimal("30.00")))
        self.assertEqual((salary.kind, salary.amount), (Kind.INCOME, Decimal("1500.00")))

    def test_collects_row_errors_and_skips_blank_lines(self):
        stream = io.StringIO(
            "date,amount,category\n"
            "2026-05-01,-10,food\n"
            ",,\n"
            "not-a-date,-5,food\n"
            "2026-05-04,,food\n"
        )
        result = read_transactions(stream)
        self.assertFalse(result.ok)
        self.assertEqual(len(result.transactions), 1)
        self.assertEqual([error.line for error in result.errors], [4, 5])
        self.assertIn("amount", result.errors[1].message)

    def test_missing_required_column(self):
        result = read_transactions(io.StringIO("date,category\n2026-05-01,food\n"))
        self.assertEqual(str(result.errors[0]), "line 1: missing column(s): amount")

    def test_empty_file(self):
        result = read_transactions(io.StringIO(""))
        self.assertFalse(result.ok)


class WriteTransactionsTests(unittest.TestCase):
    def test_round_trip(self):
        transactions = [
            Transaction(date=date(2026, 6, 1), amount="19.99", category="music", description="vinyl, used"),
            Transaction(date=date(2026, 6, 2), amount="50", category="refund", kind=Kind.INCOME),
        ]
        buffer = io.StringIO()
        self.assertEqual(write_transactions(buffer, transactions), 2)

        buffer.seek(0)
        result = read_transactions(buffer)
        self.assertTrue(result.ok)
        restored = [(t.date, t.amount, t.category, t.description, t.kind) for t in result.transactions]
        expected = [(t.date, t.amount, t.category, t.description, t.kind) for t in transactions]
        self.assertEqual(restored, expected)


if __name__ == "__main__":
    unittest.main()
