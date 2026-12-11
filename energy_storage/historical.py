"""Import hourly market price CSVs and evaluate a chronological forecast."""
import argparse
import csv
import json
import math
from datetime import datetime, timezone, timedelta
from .forecast import backtest
from .dispatch import optimize

def load_prices(path):
    timestamps, prices = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not {"timestamp", "price_usd_mwh"}.issubset(reader.fieldnames or []):
            raise ValueError("Expected timestamp and price_usd_mwh columns")
        for row in reader:
            stamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
            if stamp.utcoffset() is None:
                raise ValueError("Timestamp must include UTC offset")
            stamp = stamp.astimezone(timezone.utc)
            price = float(row["price_usd_mwh"])
            if not math.isfinite(price):
                raise ValueError("Price must be finite")
            if timestamps and stamp-timestamps[-1] != timedelta(hours=1):
                raise ValueError("Prices must be ordered, unique and hourly without gaps")
            timestamps.append(stamp)
            prices.append(price)
    if not prices:
        raise ValueError("Empty price series")
    return timestamps, prices

def analyze_file(path):
    timestamps, prices = load_prices(path)
    return {"start": timestamps[0].isoformat(), "end": timestamps[-1].isoformat(),
            "observations": len(prices), "forecast": backtest(prices),
            "last_day_perfect_foresight": optimize(prices[-24:])}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv")
    args = parser.parse_args()
    print(json.dumps(analyze_file(args.csv), indent=2))
