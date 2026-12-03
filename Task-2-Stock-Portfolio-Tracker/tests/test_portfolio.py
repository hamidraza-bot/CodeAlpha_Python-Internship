import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from portfolio import Portfolio, PriceProvider


class PortfolioTests(unittest.TestCase):
    def setUp(self) -> None:
        self.provider = PriceProvider()
        self.provider.set_price("TEST", 150.0)
        self.portfolio = Portfolio(provider=self.provider)

    def test_add_and_value(self) -> None:
        self.portfolio.add("TEST", 10, 100.0)
        self.assertEqual(self.portfolio.current_value("TEST"), 1500.0)
        self.assertEqual(self.portfolio.profit_loss("TEST"), 500.0)

    def test_repeat_buy_uses_weighted_average(self) -> None:
        self.portfolio.add("TEST", 10, 100.0)
        holding = self.portfolio.add("TEST", 10, 200.0)
        self.assertEqual(holding.quantity, 20)
        self.assertEqual(holding.buy_price, 150.0)

    def test_partial_and_full_remove(self) -> None:
        self.portfolio.add("TEST", 10, 100.0)
        self.portfolio.remove("TEST", 4)
        self.assertEqual(self.portfolio.holdings["TEST"].quantity, 6)
        self.portfolio.remove("TEST")
        self.assertNotIn("TEST", self.portfolio.holdings)

    def test_remove_missing_raises(self) -> None:
        with self.assertRaises(KeyError):
            self.portfolio.remove("NOPE")

    def test_invalid_holding_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.portfolio.add("TEST", 0, 100.0)
        with self.assertRaises(ValueError):
            self.portfolio.add("TEST", 5, -1.0)

    def test_unknown_ticker_price_raises(self) -> None:
        self.portfolio.add("ZZZZ", 1, 10.0)
        with self.assertRaises(KeyError):
            self.portfolio.current_value("ZZZZ")

    def test_totals_and_allocation(self) -> None:
        self.provider.set_price("AAA", 100.0)
        self.provider.set_price("BBB", 300.0)
        self.portfolio.add("AAA", 10, 80.0)   # value 1000
        self.portfolio.add("BBB", 10, 250.0)  # value 3000
        totals = self.portfolio.totals()
        self.assertEqual(totals["invested"], 3300.0)
        self.assertEqual(totals["current_value"], 4000.0)
        self.assertEqual(totals["profit_loss"], 700.0)
        rows = {r["ticker"]: r for r in self.portfolio.report_rows()}
        self.assertEqual(rows["AAA"]["allocation_pct"], 25.0)
        self.assertEqual(rows["BBB"]["allocation_pct"], 75.0)

    def test_save_load_and_export_round_trip(self) -> None:
        self.portfolio.add("TEST", 3, 120.0)
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            saved = self.portfolio.save(base / "p.json")
            loaded = Portfolio.load(saved, provider=self.provider)
            self.assertEqual(loaded.holdings["TEST"].quantity, 3)

            csv_path = self.portfolio.export_csv(base / "r.csv")
            with csv_path.open(newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(rows[0]["ticker"], "TEST")
            self.assertEqual(rows[0]["current_value"], "450.0")

            txt = self.portfolio.export_txt(base / "r.txt").read_text(encoding="utf-8")
            self.assertIn("TEST", txt)
            self.assertIn("P/L", txt)


if __name__ == "__main__":
    unittest.main()
