# Energy Storage Optimization Platform

[![Application checks](https://github.com/rishitha-cloud201/Energy-Storage-Repository-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/rishitha-cloud201/Energy-Storage-Repository-platform/actions/workflows/ci.yml)

**Stack:** Python · FastAPI · SciPy/HiGHS · React · TypeScript · PostgreSQL · Docker

An independent research application for exploring battery arbitrage in electricity markets. Given hourly prices, the solver chooses when to buy, store and sell electricity while respecting physical constraints.

## Run locally

Requires Docker with Compose.

```sh
docker compose up --build
```

Dashboard: http://localhost:8080  
OpenAPI: http://localhost:8000/docs

Without Docker, install Python 3.12 dependencies with `pip install -r requirements.txt` and run `uvicorn energy_storage.api:app`. In a second terminal, enter frontend and run `npm install && npm run dev`. Without DATABASE_URL, dispatch results are not persisted.

## Architecture

React/TypeScript → FastAPI → SciPy MILP solver / NumPy scenarios → PostgreSQL (dispatch results).
The UI uses an nginx reverse proxy in Docker. The optimization engine has no database or HTTP dependencies.

## Model

For each one-hour interval, choose charge c, discharge d, stored energy e and binary charging mode z. Maximize sum of price times (d-c) minus degradation cost times (c+d). Energy balance is e[t] = e[t-1] + efficiency*c[t] - d[t]/efficiency. Power and energy are bounded; binary mode prevents simultaneous charging and discharging. Terminal energy equals initial energy to avoid valuing free initial inventory as profit.

The efficiency parameter applies separately to charging and discharging. A value of 0.95 implies round-trip efficiency of 0.9025.

## API

- GET /health
- POST /api/dispatch: accepts battery parameters, seed and hours, or explicit hourly prices.
- POST /api/risk: evaluates seeded synthetic price scenarios; returns mean and empirical 5th/95th percentiles.
- GET /api/runs/{run_id}: retrieve a persisted dispatch.

Example request:

```json
{"prices":[10,100],"battery":{"capacity_mwh":10,"power_mw":5,"efficiency":1,"initial_mwh":0,"degradation_cost":0}}
```

Expected net revenue: $450, with 5 MWh charged then discharged.

## Validation

GitHub Actions checks the backend, frontend and a PostgreSQL persistence round-trip against an isolated database. See [verification guide](docs/verification.md) for the exact commands, evidence boundaries and further work.


Run `python -m pytest -q` and `cd frontend && npm install && npm run build`. GitHub Actions runs these checks. The GAMS reference model and SAS summary are illustrative examples requiring their respective runtimes; they are not validated by Python CI.

## Limitations

Prices are synthetic, not live market data. Each scenario assumes perfect foresight, so revenue is an upper bound rather than an actionable forecast. The model omits ancillary services, network constraints, market fees and detailed battery aging. Small scenario samples do not establish reliable tail risk. Local Docker credentials are development-only; authentication, migrations, rate limiting and production deployment remain future work.

This is an independent portfolio project, not affiliated with Ascend Analytics.

## Polyglot integration lab

An ASP.NET Core gateway, reproducible scenario CSV export, and SAS/GAMS reference programs are described in [the integration guide](docs/polyglot.md). The gateway has a CI integration check; SAS and GAMS execution require separate runtime verification.
