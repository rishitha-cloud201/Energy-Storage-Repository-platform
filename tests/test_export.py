import csv
import math
from energy_storage.export import export

def test_export(tmp_path):
    path = tmp_path / "scenarios.csv"
    export(path, 2)
    rows = list(csv.DictReader(path.open()))
    assert len(rows) == 2
    assert all(math.isfinite(float(row["revenue_usd"])) for row in rows)
