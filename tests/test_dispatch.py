import pytest

from energy_storage.dispatch import Battery, optimize
from energy_storage.market import simulate_prices


def test_profitable_arbitrage():
    result = optimize([10, 100], Battery(10, 5, 1, 0, 0))
    assert result["net_revenue_usd"] == pytest.approx(450)
    assert result["schedule"][-1]["energy_mwh"] == pytest.approx(0)


def test_flat_prices():
    assert optimize([40] * 24)["net_revenue_usd"] == pytest.approx(0)


def test_physical_constraints_with_negative_prices():
    b = Battery()
    result = optimize([-100, -80, 30, 90], b)
    previous = b.initial_mwh
    for row in result["schedule"]:
        c, d, e = row["charge_mw"], row["discharge_mw"], row["energy_mwh"]
        assert -1e-6 <= e <= b.capacity_mwh + 1e-6
        assert -1e-6 <= c <= b.power_mw + 1e-6
        assert -1e-6 <= d <= b.power_mw + 1e-6
        assert c * d == pytest.approx(0, abs=1e-6)
        assert e == pytest.approx(previous + b.efficiency*c - d/b.efficiency)
        previous = e
    assert previous == pytest.approx(b.initial_mwh)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        Battery(efficiency=0)
    with pytest.raises(ValueError):
        optimize([float("nan")])


def test_seeded_prices():
    assert simulate_prices(seed=7) == simulate_prices(seed=7)
    assert len(simulate_prices()) == 24
