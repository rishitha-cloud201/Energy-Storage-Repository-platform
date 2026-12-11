# Verification and evidence

This project intentionally separates **implemented**, **automatically tested** and **not yet verified** features.

## Tests

- `python -m pytest -q` runs optimizer constraints, synthetic scenario reproducibility, validation, and FastAPI contract tests.
- If `DATABASE_URL` is configured, the PostgreSQL round-trip integration test also runs. CI's `database` job supplies an isolated PostgreSQL 16 service.
- `cd frontend && npm install && npm run build` checks TypeScript and the production frontend build.

## Repeatable demonstration

With Docker installed:

```sh
docker compose up --build -d
curl http://localhost:8000/health
curl -X POST http://localhost:8000/api/dispatch \
  -H "Content-Type: application/json" \
  -d '{"prices":[10,100],"battery":{"capacity_mwh":10,"power_mw":5,"efficiency":1,"initial_mwh":0,"degradation_cost":0}}'
```

The expected net revenue for that two-hour fixture is $450 before market fees. Visit http://localhost:8080 for the dashboard. Tear down with `docker compose down`.

## Modeling boundaries

The synthetic price generator is illustrative, not a validated market forecast. Monte Carlo scenarios assume perfect foresight. Percentiles describe *model-generated* revenue results, not guaranteed trading returns. GAMS and SAS are standalone illustrative references and are **not** checked by Python CI. The Docker stack is suitable for a local demo, not internet-facing production.

## Good next improvements

- Add historical market data and train/test splitting before describing the model as forecasting.
- Build a walk-forward or rolling-horizon simulation to remove perfect foresight.
- Add solver sensitivity tests, infeasibility traces and authenticated API access.
- Measure API latency and track model versions.
