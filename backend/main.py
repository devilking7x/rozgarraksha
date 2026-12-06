"""RozgarRaksha backend — FastAPI app.

Endpoints:
  GET  /health   — liveness + whether a trained model is loaded
  POST /predict  — fraud score 0-100 + red flags + SAFE/CAUTION/UNSAFE verdict

The rule engine (rules.py) always runs. The DistilBERT model is used only
when a trained model exists at ml/model/ — otherwise model_probability is
null and the score comes from the rules alone.
"""

from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel, Field

from rules import run_rules

app = FastAPI(title="RozgarRaksha API", version="0.1.0")

MODEL_DIR = Path(__file__).resolve().parent.parent / "ml" / "model"

# TODO: load the fine-tuned DistilBERT model here once ml/train.py has been
# run and ml/model/ exists. Until then the API is rules-only.
MODEL_LOADED = (MODEL_DIR / "config.json").exists()


class PredictRequest(BaseModel):
    text: str = Field(default="", description="Full job posting text")
    url: str = Field(default="", description="Job posting URL (optional)")


class PredictResponse(BaseModel):
    fraud_score: int
    verdict: str
    red_flags: list[str]
    model_probability: float | None
    rules_triggered: int


def verdict_for(score: int) -> str:
    if score >= 70:
        return "UNSAFE"
    if score >= 30:
        return "CAUTION"
    return "SAFE"


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model_loaded": MODEL_LOADED}


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest) -> PredictResponse:
    text = (req.text or "").strip()
    flags = run_rules(text)

    # Rules-only scoring for now: each fired rule adds weight.
    # Weights: fee keyword 40, free-email HR 20, chat-only 20, salary 20.
    weights = {"Fee keyword": 40, "HR contact uses free email": 20,
               "Contact only via chat app": 20, "Salary outlier": 20}
    score = 0
    for flag in flags:
        for key, weight in weights.items():
            if flag.startswith(key):
                score += weight
                break
    score = min(score, 100)

    # TODO: once the model is trained, combine:
    #   score = round(0.6 * model_probability * 100 + 0.4 * rule_score)
    return PredictResponse(
        fraud_score=score,
        verdict=verdict_for(score),
        red_flags=flags,
        model_probability=None,  # null until a trained model is loaded
        rules_triggered=len(flags),
    )
