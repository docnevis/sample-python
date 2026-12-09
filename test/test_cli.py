import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from ledger.cli import EXIT_ERROR, EXIT_OK, main
from ledger.storage import load_ledger


class CliTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.data_file = self.root / "ledger.json"

    def run_cli(self, *arguments):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["--file", str(self.data_file), *arguments])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_add_list_and_remove(self):
        code, output, _ = self.run_cli("add", "12.30", "Lunch", "-d", "ramen", "--date", "2026-07-01")
        self.assertEqual(code, EXIT_OK)
        self.assertIn("Added expense", output)

        (transaction,) = list(load_ledger(self.data_file))
        _, listing, _ = self.run_cli("list")
        self.assertIn(transaction.id, listing)
        self.assertIn("-12.30", listing)

        code, output, _ = self.run_cli("remove", transaction.id)
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(len(load_ledger(self.data_file)), 0)

    def test_search(self):
        self.run_cli("add", "12.30", "Lunch", "-d", "Ramen bowl", "--date", "2026-07-01")
        self.run_cli("add", "3", "lunch", "-d", "coffee", "--date", "2026-07-02")
        self.run_cli("add", "1500", "Salary", "--income", "--date", "2026-07-03")

        _, listing, _ = self.run_cli("list", "--search", "RAMEN")
        self.assertIn("Ramen bowl", listing)
        self.assertNotIn("coffee", listing)

    def test_balance(self):
        self.run_cli("add", "12.30", "Lunch", "--date", "2026-07-01")
        self.run_cli("add", "1500", "Salary", "--income", "--date", "2026-07-03")
        _, output, _ = self.run_cli("balance")
        self.assertEqual(output.strip(), "Balance: 1487.70")
        _, output, _ = self.run_cli("balance", "--to", "2026-07-02")
        self.assertEqual(output.strip(), "Balance: -12.30")

    def test_top(self):
        _, output, _ = self.run_cli("top")
        self.assertEqual(output.strip(), "No expenses.")
        self.run_cli("add", "12.30", "Lunch", "--date", "2026-07-01")
        self.run_cli("add", "80", "Shoes", "--date", "2026-07-02")
        self.run_cli("add", "3", "Coffee", "--date", "2026-07-03")
        self.run_cli("add", "1500", "Salary", "--income", "--date", "2026-07-04")
        _, output, _ = self.run_cli("top", "-n", "2")
        self.assertEqual(output.splitlines(), ["2026-07-02  80.00  shoes", "2026-07-01  12.30  lunch"])

    def test_months(self):
        _, output, _ = self.run_cli("months")
        self.assertEqual(output.strip(), "No transactions.")
        self.run_cli("add", "12.30", "Lunch", "--date", "2026-07-01")
        self.run_cli("add", "3", "Coffee", "--date", "2026-07-02")
        self.run_cli("add", "1500", "Salary", "--income", "--date", "2026-08-01")
        _, output, _ = self.run_cli("months")
        self.assertEqual(output.splitlines(), ["2026-07  2 transaction(s)", "2026-08  1 transaction(s)"])

    def test_categories(self):
        _, output, _ = self.run_cli("categories")
        self.assertEqual(output.strip(), "No expenses.")
        self.run_cli("add", "12.30", "Lunch", "--date", "2026-07-01")
        self.run_cli("add", "80", "Shoes", "--date", "2026-07-02")
        self.run_cli("add", "7.70", "Lunch", "--date", "2026-07-03")
        self.run_cli("add", "1500", "Salary", "--income", "--date", "2026-07-04")
        _, output, _ = self.run_cli("categories")
        self.assertEqual(output.splitlines(), ["shoes  80.00", "lunch  20.00"])
        _, output, _ = self.run_cli("categories", "--income")
        self.assertEqual(output.splitlines(), ["salary  1500.00"])

    def test_count(self):
        _, output, _ = self.run_cli("count")
        self.assertEqual(output.strip(), "0 transaction(s)")
        self.run_cli("add", "12.30", "Lunch", "--date", "2026-07-01")
        self.run_cli("add", "1500", "Salary", "--income", "--date", "2026-07-04")
        _, output, _ = self.run_cli("count")
        self.assertEqual(output.strip(), "2 transaction(s)")

    def test_invalid_amount_reports_error_and_does_not_save(self):
        code, _, errors = self.run_cli("add", "lots", "misc")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("invalid amount", errors)
        self.assertFalse(self.data_file.exists())

    def test_import_summary_and_budget(self):
        csv_path = self.root / "bank.csv"
        csv_path.write_text(
            "date,amount,category,description\n"
            "2026-08-01,3000,salary,august pay\n"
            "2026-08-03,-1200,rent,\n"
            "2026-08-09,-250.75,groceries,market\n",
            encoding="utf-8",
        )
        code, output, _ = self.run_cli("import", str(csv_path))
        self.assertEqual(code, EXIT_OK)
        self.assertIn("Imported 3", output)

        _, summary, _ = self.run_cli("summary", "--month", "2026-08")
        self.assertIn("Summary for August 2026", summary)
        self.assertIn("1,549.25", summary)

        self.run_cli("budget", "set", "groceries", "200")
        _, report, _ = self.run_cli("budget", "show", "--month", "2026-08")
        self.assertIn("OVER", report)
        self.assertIn("1 of 1 budget(s) exceeded.", report)

    def test_import_aborts_on_invalid_rows_unless_skipped(self):
        csv_path = self.root / "bad.csv"
        csv_path.write_text("date,amount,category\n2026-08-01,-5,food\nbad,-5,food\n", encoding="utf-8")

        code, _, errors = self.run_cli("import", str(csv_path))
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("line 3", errors)
        self.assertFalse(self.data_file.exists())

        code, output, _ = self.run_cli("import", str(csv_path), "--skip-invalid")
        self.assertEqual(code, EXIT_OK)
        self.assertIn("Imported 1", output)

    def test_export_writes_csv(self):
        self.run_cli("add", "5", "coffee", "--date", "2026-09-01")
        export_path = self.root / "out.csv"
        code, _, _ = self.run_cli("export", str(export_path))
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(
            export_path.read_text(encoding="utf-8").splitlines(),
            ["date,amount,category,description,kind", "2026-09-01,5.00,coffee,,expense"],
        )

    def test_corrupt_data_file(self):
        self.data_file.write_text(json.dumps({"version": 99}), encoding="utf-8")
        code, _, errors = self.run_cli("list")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("unsupported ledger format version", errors)


if __name__ == "__main__":
    unittest.main()
