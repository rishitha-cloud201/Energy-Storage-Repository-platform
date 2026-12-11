from uuid import UUID
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from .dispatch import Battery, optimize
from .market import simulate_prices
from .risk import analyze
from .storage import save, load

app = FastAPI(title="Energy Storage Analytics", version="0.1.0")


class BatteryInput(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    capacity_mwh: float = Field(20, gt=0, le=10000)
    power_mw: float = Field(5, gt=0, le=10000)
    efficiency: float = Field(.95, gt=0, le=1)
    initial_mwh: float = Field(10, ge=0)
    degradation_cost: float = Field(2, ge=0)


class Scenario(BaseModel):
    battery: BatteryInput = Field(default_factory=BatteryInput)
    hours: int = Field(24, ge=1, le=168)
    seed: int = Field(42, ge=0, le=2**32-1)
    prices: list[float] | None = Field(None, min_length=1, max_length=168)


class RiskRequest(Scenario):
    scenarios: int = Field(10, ge=2, le=20)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/dispatch")
def dispatch(request: Scenario):
    try:
        result = optimize(request.prices if request.prices is not None else
                          simulate_prices(request.hours, request.seed),
                          Battery(**request.battery.model_dump()))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    return {**result, "run_id": save(result)}


@app.get("/api/runs/{run_id}")
def get_run(run_id: UUID):
    result = load(run_id)
    if result is None:
        raise HTTPException(404, "Run not found")
    return result


@app.post("/api/risk")
def risk(request: RiskRequest):
    if request.prices is not None:
        raise HTTPException(422, "Risk analysis uses synthetic scenarios only")
    try:
        return analyze(Battery(**request.battery.model_dump()), request.hours,
                       request.seed, request.scenarios)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
