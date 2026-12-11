"""Export reproducible synthetic scenario results for external analytics."""
import argparse
import csv
from .dispatch import Battery, optimize
from .market import simulate_prices

def export(path, scenarios=10, seed=42):
    if not 2 <= scenarios <= 100:
        raise ValueError("scenarios must be between 2 and 100")
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["scenario", "revenue_usd"])
        for i in range(scenarios):
            result = optimize(simulate_prices(24, seed+i), Battery())
            writer.writerow([i+1, result["net_revenue_usd"]])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--scenarios", type=int, default=10)
    args = parser.parse_args()
    export(args.path, args.scenarios)
