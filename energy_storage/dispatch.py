"""Hourly battery arbitrage using mixed-integer linear optimization."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


@dataclass(frozen=True)
class Battery:
    capacity_mwh: float = 20
    power_mw: float = 5
    efficiency: float = 0.95
    initial_mwh: float = 10
    degradation_cost: float = 2

    def __post_init__(self):
        values = [self.capacity_mwh, self.power_mw, self.efficiency,
                  self.initial_mwh, self.degradation_cost]
        if not np.isfinite(values).all():
            raise ValueError("Battery parameters must be finite")
        if not (self.capacity_mwh > 0 and self.power_mw > 0
                and 0 < self.efficiency <= 1
                and 0 <= self.initial_mwh <= self.capacity_mwh
                and self.degradation_cost >= 0):
            raise ValueError("Invalid battery parameters")


def optimize(prices, battery: Battery = Battery()):
    """Return hourly dispatch with equal initial and terminal stored energy.

    Prices are USD/MWh; each interval is one hour. A binary variable
    prevents simultaneous charging and discharging, including negative prices.
    """
    p = np.asarray(prices, dtype=float)
    if p.ndim != 1 or not 1 <= len(p) <= 168 or not np.isfinite(p).all():
        raise ValueError("Provide 1 to 168 finite hourly prices")
    n = len(p)
    # Decision vector: charge, discharge, end-of-hour energy, charging mode.
    cost = np.r_[p + battery.degradation_cost,
                 -p + battery.degradation_cost, np.zeros(2 * n)]
    rows, lower, upper = [], [], []
    for t in range(n):
        row = np.zeros(4 * n)
        row[t] = -battery.efficiency
        row[n + t] = 1 / battery.efficiency
        row[2 * n + t] = 1
        if t:
            row[2 * n + t - 1] = -1
        rhs = battery.initial_mwh if t == 0 else 0
        rows.append(row); lower.append(rhs); upper.append(rhs)
        row = np.zeros(4 * n)
        row[t] = 1
        row[3 * n + t] = -battery.power_mw
        rows.append(row); lower.append(-np.inf); upper.append(0)
        row = np.zeros(4 * n)
        row[n + t] = 1
        row[3 * n + t] = battery.power_mw
        rows.append(row); lower.append(-np.inf); upper.append(battery.power_mw)
    row = np.zeros(4 * n)
    row[3 * n - 1] = 1
    rows.append(row); lower.append(battery.initial_mwh); upper.append(battery.initial_mwh)
    result = milp(
        cost, integrality=np.r_[np.zeros(3 * n), np.ones(n)],
        bounds=Bounds(np.zeros(4 * n), np.repeat(
            [battery.power_mw, battery.power_mw, battery.capacity_mwh, 1], n)),
        constraints=LinearConstraint(np.array(rows), lower, upper),
        options={"time_limit": 15.0},
    )
    if not result.success:
        raise RuntimeError("Dispatch solver did not reach an optimum")
    charge, discharge, energy, _ = np.split(result.x, 4)
    return {
        "net_revenue_usd": float(-result.fun),
        "gross_revenue_usd": float(p @ (discharge - charge)),
        "schedule": [
            {"hour": t, "price_usd_mwh": float(p[t]),
             "charge_mw": float(charge[t]), "discharge_mw": float(discharge[t]),
             "energy_mwh": float(energy[t])}
            for t in range(n)
        ],
    }
