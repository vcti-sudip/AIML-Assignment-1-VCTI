from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field


LOGGER = logging.getLogger(__name__)
FEATURE_COLUMNS = [
    "median_income",
    "housing_median_age",
    "total_rooms",
    "longitude",
    "latitude",
]
DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[2] / "notebooks" / "random_forest.pkl"


class PredictionRequest(BaseModel):
    """Inputs expected by the trained random-forest model."""

    model_config = ConfigDict(extra="forbid")

    median_income: float = Field(..., gt=0, description="Median income in tens of thousands of US dollars")
    housing_median_age: float = Field(..., ge=1, le=60)
    total_rooms: float = Field(..., gt=0)
    longitude: float = Field(..., ge=-125, le=-114)
    latitude: float = Field(..., ge=32, le=43)


class PredictionResponse(BaseModel):
    predicted_house_price: float
    currency: str = "USD"


def get_model_path() -> Path:
    """Return the mounted model path, with a convenient local-development default."""
    return Path(os.getenv("MODEL_PATH", str(DEFAULT_MODEL_PATH)))


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_path = get_model_path()
    if not model_path.is_file():
        raise RuntimeError(
            f"Model file was not found at {model_path}. "
            "Set MODEL_PATH or mount random_forest.pkl at that location."
        )

    model = joblib.load(model_path)
    model_features = list(getattr(model, "feature_names_in_", []))
    if model_features and model_features != FEATURE_COLUMNS:
        raise RuntimeError(
            "The model feature schema does not match this API. "
            f"Expected {FEATURE_COLUMNS}; model expects {model_features}."
        )

    app.state.model = model
    LOGGER.info("Loaded model from %s", model_path)
    yield
    app.state.model = None


app = FastAPI(
    title="California House Price Prediction API",
    version="1.0.0",
    description="Predicts California house values with the private random-forest model.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
def health(request: Request) -> dict[str, str]:
    if getattr(request.app.state, "model", None) is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest, request: Request) -> PredictionResponse:
    model = getattr(request.app.state, "model", None)
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    features = pd.DataFrame([payload.model_dump()], columns=FEATURE_COLUMNS)
    prediction = float(model.predict(features)[0])
    return PredictionResponse(predicted_house_price=round(prediction, 2))
