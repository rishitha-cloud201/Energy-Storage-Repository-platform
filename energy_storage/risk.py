import numpy as np
from .dispatch import optimize
from .market import simulate_prices


def analyze(battery, hours=24, seed=42, scenarios=10):
    rng = np.random.default_rng(seed)
    revenues = [optimize(simulate_prices(hours, int(s)), battery)["net_revenue_usd"]
                for s in rng.integers(0, 2**31, size=scenarios)]
    return {"revenues_usd": revenues, "mean_usd": float(np.mean(revenues)),
            "p05_usd": float(np.quantile(revenues, .05)),
            "p95_usd": float(np.quantile(revenues, .95))}
