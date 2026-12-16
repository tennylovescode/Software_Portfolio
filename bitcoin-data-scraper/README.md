# Bitcoin Data Scraper & Analyser

A Python command-line project that retrieves the current Bitcoin price in USD from CoinGecko, appends timestamped snapshots to a CSV file, calculates descriptive statistics and plots the recorded price history.

## Features

- Fetches BTC/USD spot price and 24-hour percentage change from CoinGecko's public API.
- Stores timestamped observations in `data/bitcoin_prices.csv`.
- Analyses observation count, latest/minimum/maximum/average price and first-to-latest percentage change.
- Generates a price-history chart from locally recorded snapshots.
- Includes unit tests for API-response parsing, validation, CSV persistence and calculations.

## Requirements

- Python 3.10+
- Internet connection for the `fetch` command.
- CoinGecko public API availability and rate limits apply.

## Setup

```bash
cd bitcoin-data-scraper
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows
# .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run these commands from this directory:

```bash
# Save one current BTC/USD observation
python bitcoin_tracker.py fetch

# Review statistics for saved observations
python bitcoin_tracker.py analyse

# Generate data/bitcoin_price_history.png
python bitcoin_tracker.py chart

# Run tests (matplotlib is not needed for the tests)
python -m unittest discover -s tests -v
```

Run `fetch` periodically to build a meaningful time series. The chart and statistics use only observations you have collected; this is not a tick-level market feed or investment advice.

## Data and privacy

The CSV file is stored locally. No API key is required by this sample endpoint. Do not use this educational project as the sole source for financial decisions.

## Technology

Python, HTTP/JSON, CoinGecko API, CSV, argparse, unittest and Matplotlib.
