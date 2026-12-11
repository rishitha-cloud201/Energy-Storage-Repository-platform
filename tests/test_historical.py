import csv
from datetime import datetime, timezone, timedelta
import pytest
from energy_storage.historical import load_prices, analyze_file

def test_historical_pipeline(tmp_path):
    path = tmp_path / "prices.csv"
    start = datetime(2025,1,1,tzinfo=timezone.utc)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp","price_usd_mwh"])
        for i in range(240):
            w.writerow([(start+timedelta(hours=i)).isoformat(), 20+i%24])
    result = analyze_file(path)
    assert result["observations"] == 240
    assert result["forecast"]["test_count"] == 72
    assert len(result["last_day_perfect_foresight"]["schedule"]) == 24

@pytest.mark.parametrize("row", ["2025-01-01T02:00:00Z,20", "2025-01-01T00:00:00Z,20", "2025-01-01T01:00:00Z,nan", "2025-01-01T01:00:00,20"])
def test_invalid_series(tmp_path,row):
    path = tmp_path / "bad.csv"
    path.write_text("timestamp,price_usd_mwh\n2025-01-01T00:00:00Z,10\n"+row+"\n")
    with pytest.raises(ValueError):
        load_prices(path)
