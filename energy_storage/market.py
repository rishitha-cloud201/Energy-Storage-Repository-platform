"""Reproducible synthetic hourly prices, not a market forecast."""
import numpy as np


def simulate_prices(hours: int = 24, seed: int = 42):
    if not 1 <= hours <= 168:
        raise ValueError("Hours must be between 1 and 168")
    rng = np.random.default_rng(seed)
    h = np.arange(hours) % 24
    evening = 45 * np.exp(-((h - 19) / 3) ** 2)
    solar = 25 * np.exp(-((h - 13) / 4) ** 2)
    return (35 + evening - solar + rng.normal(0, 5, hours)).tolist()
