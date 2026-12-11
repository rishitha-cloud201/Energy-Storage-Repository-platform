import numpy as np
import pytest
from energy_storage.forecast import backtest

def test_periodic_series():
    p = 30+10*np.sin(np.arange(240)*2*np.pi/24)
    r = backtest(p)
    assert r["test_count"] == 72
    assert r["ridge"]["mae"] < r["persistence"]["mae"]

def test_invalid_series():
    with pytest.raises(ValueError):
        backtest([1,2,float("nan")])
