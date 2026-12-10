from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from txcommon import env, to_light

from app.data import N_FEATURES
from app.models import ModelRegistry

DEFAULT_VERSION = env("MODEL_VERSION", "v2-random-forest")
MAX_BATCH = 1000

app = FastAPI(title="Elliptic Risk Model API", version="1.0.0")


class PredictRequest(BaseModel):
    rows: list[list[float]] = Field(..., min_length=1, max_length=MAX_BATCH,
                                    description=f"One list of {N_FEATURES} variables per transaction")
    model_version: str | None = None
    explain: bool = True


class Prediction(BaseModel):
    score: float
    light: str
    reasons: list[dict] | None = None


class PredictResponse(BaseModel):
    model_version: str
    predictions: list[Prediction]


class ModelService:
    def __init__(self, registry):
        self.registry = registry
        self._load = lru_cache(maxsize=4)(registry.load)

    def get(self, version):
        try:
            return self._load(version)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc


_service = ModelService(ModelRegistry())


def get_service():
    return _service


@app.get("/health")
def health(service: ModelService = Depends(get_service)):
    service.get(DEFAULT_VERSION)
    return {"status": "ok", "default_model": DEFAULT_VERSION}


@app.get("/models")
def models(service: ModelService = Depends(get_service)):
    available = []
    for version in service.registry.versions():
        meta = service.registry.metadata(version)
        available.append({"version": version, "description": meta["description"], "metrics": meta["metrics"], "split": meta["split"]})
    return {"default": DEFAULT_VERSION, "available": available}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest, service: ModelService = Depends(get_service)):
    if any(len(r) != N_FEATURES for r in request.rows):
        raise HTTPException(status_code=422, detail=f"Each row needs exactly {N_FEATURES} variables")
    version = request.model_version or DEFAULT_VERSION
    model, _ = service.get(version)
    scores = model.predict_proba(request.rows)
    reasons = model.reasons(request.rows) if request.explain else [None] * len(scores)
    return PredictResponse(model_version=version, predictions=[
        Prediction(score=round(float(s), 4), light=to_light(s), reasons=r) for s, r in zip(scores, reasons)])
