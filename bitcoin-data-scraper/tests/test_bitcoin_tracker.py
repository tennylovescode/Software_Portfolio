import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bitcoin_tracker import analyse, fetch_price, save_snapshot


class BitcoinTrackerTests(unittest.TestCase):
    def test_fetch_price_parses_api_payload(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return b'{"bitcoin":{"usd":65000.5,"usd_24h_change":1.25}}'

        result = fetch_price(opener=lambda *args, **kwargs: FakeResponse())
        self.assertEqual(result["asset"], "BTC")
        self.assertEqual(result["price_usd"], 65000.5)
        self.assertEqual(result["change_24h_pct"], 1.25)

    def test_fetch_price_rejects_missing_price(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return b'{"bitcoin":{}}'

        with self.assertRaises(ValueError):
            fetch_price(opener=lambda *args, **kwargs: FakeResponse())

    def test_save_and_analyse_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "prices.csv"
            for price in (100.0, 110.0, 105.0):
                save_snapshot({
                    "timestamp_utc": "2026-01-01T00:00:00+00:00",
                    "asset": "BTC",
                    "price_usd": price,
                    "change_24h_pct": 0.0,
                }, path)
            result = analyse(path)
            self.assertEqual(result["observations"], 3)
            self.assertEqual(result["latest_usd"], 105.0)
            self.assertAlmostEqual(result["average_usd"], 105.0)
            self.assertAlmostEqual(result["change_first_to_latest_pct"], 5.0)


if __name__ == "__main__":
    unittest.main()
