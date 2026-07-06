"""
SkyRate - Prediction Utilities
--------------------------------
Loads the trained pipelines + metadata and exposes helper functions used
by the FastAPI routes in main.py.
"""
import os
import json
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_DIR = os.path.join(BASE_DIR, "ml", "saved")

RATING_COLS = [
    "seat_comfort", "food", "wifi", "cleanliness", "boarding",
    "baggage", "leg_room", "entertainment", "online_support",
]
FEATURE_COLS = [
    "customer_type", "travel_type", "travel_class",
    "flight_distance", "departure_delay", "arrival_delay",
] + RATING_COLS

_MODELS = {}
_METADATA = None


def models_exist() -> bool:
    return all(
        os.path.exists(os.path.join(SAVE_DIR, f"{name}_model.joblib"))
        for name in ("rf", "gb", "svm")
    ) and os.path.exists(os.path.join(SAVE_DIR, "metadata.json"))


def load_models():
    """Load (or lazily reload) the three trained pipelines + metadata."""
    global _MODELS, _METADATA
    if not _MODELS:
        for name in ("rf", "gb", "svm"):
            _MODELS[name] = joblib.load(os.path.join(SAVE_DIR, f"{name}_model.joblib"))
    if _METADATA is None:
        with open(os.path.join(SAVE_DIR, "metadata.json")) as f:
            _METADATA = json.load(f)
    return _MODELS, _METADATA


def _row_to_df(payload: dict) -> pd.DataFrame:
    row = {col: payload[col] for col in FEATURE_COLS}
    return pd.DataFrame([row])


def predict_one(payload: dict, model_choice: str = "rf"):
    models, meta = load_models()
    model = models.get(model_choice, models["rf"])
    df = _row_to_df(payload)

    proba = model.predict_proba(df)[0]
    classes = list(model.classes_)
    proba_map = {cls: round(float(p) * 100, 2) for cls, p in zip(classes, proba)}
    result = max(proba_map, key=proba_map.get)

    # ---- Key driver / pain point analysis ----
    importance = meta["rating_feature_importance"]
    pain_scores = {
        col: importance.get(col, 0) * (5 - payload[col]) for col in RATING_COLS
    }
    pain_point = max(pain_scores, key=pain_scores.get)

    # ---- Benchmark comparison ----
    averages = meta["dataset_averages"]
    benchmark = [
        {
            "feature": col,
            "your_score": payload[col],
            "average_score": averages.get(col, 0),
        }
        for col in RATING_COLS
    ]

    radar_data = [{"feature": col, "rating": payload[col]} for col in RATING_COLS]

    feature_importance_list = sorted(
        [{"feature": k, "importance": v} for k, v in importance.items()],
        key=lambda x: x["importance"], reverse=True,
    )

    return {
        "result": result,
        "probability": proba_map,
        "confidence": proba_map[result],
        "feature_importance": feature_importance_list,
        "pain_point": {
            "feature": pain_point,
            "rating": payload[pain_point],
        },
        "benchmark_comparison": benchmark,
        "radar_data": radar_data,
        "model_used": model_choice,
    }


def predict_batch(df: pd.DataFrame, model_choice: str = "rf"):
    models, meta = load_models()
    model = models.get(model_choice, models["rf"])

    missing = [c for c in FEATURE_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    X = df[FEATURE_COLS].copy()
    preds = model.predict(X)
    proba = model.predict_proba(X)
    classes = list(model.classes_)

    out = df.copy()
    out["result"] = preds
    for i, cls in enumerate(classes):
        out[f"prob_{cls.lower()}"] = (proba[:, i] * 100).round(2)
    out["confidence"] = proba.max(axis=1).round(4) * 100
    out["model_used"] = model_choice
    return out


def get_metadata():
    _, meta = load_models()
    return meta
