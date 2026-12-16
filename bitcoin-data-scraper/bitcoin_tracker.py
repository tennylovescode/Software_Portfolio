"""Collect and analyse Bitcoin spot-price snapshots from CoinGecko.

Usage:
    python bitcoin_tracker.py fetch
    python bitcoin_tracker.py analyse
    python bitcoin_tracker.py chart

The public CoinGecko endpoint is rate-limited; use fetch responsibly.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json

DATA_DIR = Path(__file__).resolve().parent / "data"
CSV_PATH = DATA_DIR / "bitcoin_prices.csv"
API_URL = "https://api.coingecko.com/api/v3/simple/price"


def fetch_price(opener=urlopen) -> dict[str, Any]:
    """Fetch the current BTC/USD price and 24-hour percentage change."""
    query = urlencode({"ids": "bitcoin", "vs_currencies": "usd", "include_24hr_change": "true"})
    request = Request(
        f"{API_URL}?{query}",
        headers={"Accept": "application/json", "User-Agent": "student-bitcoin-analysis/1.0"},
    )
    try:
        with opener(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Could not reach CoinGecko: {exc}") from exc

    bitcoin = payload.get("bitcoin", {})
    price = bitcoin.get("usd")
    change = bitcoin.get("usd_24h_change")
    if not isinstance(price, (int, float)) or price <= 0:
        raise ValueError("The API response did not contain a valid BTC/USD price.")

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "asset": "BTC",
        "price_usd": round(float(price), 2),
        "change_24h_pct": "" if change is None else round(float(change), 4),
    }


def save_snapshot(snapshot: dict[str, Any], path: Path = CSV_PATH) -> None:
    """Append a validated snapshot to the CSV history file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["timestamp_utc", "asset", "price_usd", "change_24h_pct"]
    needs_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        if needs_header:
            writer.writeheader()
        writer.writerow(snapshot)


def load_prices(path: Path = CSV_PATH) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def analyse(path: Path = CSV_PATH) -> dict[str, float | int]:
    """Return basic descriptive statistics for recorded BTC prices."""
    rows = load_prices(path)
    prices = [float(row["price_usd"]) for row in rows if row.get("price_usd")]
    if not prices:
        raise ValueError("No price history found. Run the fetch command first.")
    return {
        "observations": len(prices),
        "latest_usd": prices[-1],
        "minimum_usd": min(prices),
        "maximum_usd": max(prices),
        "average_usd": mean(prices),
        "change_first_to_latest_pct": ((prices[-1] / prices[0]) - 1) * 100 if len(prices) > 1 else 0.0,
    }


def create_chart(path: Path = CSV_PATH, output: Path | None = None) -> Path:
    """Plot saved snapshots. Requires matplotlib (see requirements.txt)."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("Install chart dependencies with: pip install -r requirements.txt") from exc

    rows = load_prices(path)
    if not rows:
        raise ValueError("No price history found. Run the fetch command first.")
    timestamps = [datetime.fromisoformat(row["timestamp_utc"]) for row in rows]
    prices = [float(row["price_usd"]) for row in rows]
    destination = output or (DATA_DIR / "bitcoin_price_history.png")
    destination.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(10, 5))
    plt.plot(timestamps, prices, marker="o", linewidth=1.8)
    plt.title("Bitcoin price snapshots")
    plt.xlabel("Timestamp (UTC)")
    plt.ylabel("Price (USD)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(destination, dpi=160)
    plt.close()
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect and analyse Bitcoin market-price snapshots.")
    parser.add_argument("command", choices=("fetch", "analyse", "chart"))
    args = parser.parse_args()

    if args.command == "fetch":
        snapshot = fetch_price()
        save_snapshot(snapshot)
        print(f"Saved BTC at ${snapshot['price_usd']:,.2f} USD ({snapshot['timestamp_utc']}).")
    elif args.command == "analyse":
        for key, value in analyse().items():
            print(f"{key.replace('_', ' ').title()}: {value:,.2f}" if isinstance(value, float) else f"{key.replace('_', ' ').title()}: {value}")
    else:
        print(f"Chart saved to {create_chart()}")


if __name__ == "__main__":
    main()
