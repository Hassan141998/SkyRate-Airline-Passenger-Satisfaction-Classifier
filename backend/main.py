"""
SkyRate - Airline Passenger Satisfaction Classifier
------------------------------------------------------
Run locally:

    cd backend
    pip install -r requirements.txt
    python main.py

Then open:  http://localhost:8000

On first run, if no trained models are found in ml/saved/, this will
automatically generate the synthetic dataset and train Random Forest,
Gradient Boosting, and SVM models (takes ~10-20 seconds).
"""
import os
import io
import sys

import pandas as pd
import uvicorn
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from database import init_db, get_db, save_result, get_distribution
from schemas import PassengerInput, PredictionResponse, DashboardStats
from ml import predict as ml_predict
from ml.train_model import train as train_models

FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")

app = FastAPI(title="SkyRate API", description="Airline Passenger Satisfaction Classifier")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    init_db()
    if not ml_predict.models_exist():
        print("No trained models found - training now (Random Forest + Gradient Boosting + SVM)...")
        train_models()
        # force reload after training
        ml_predict._MODELS = {}
        ml_predict._METADATA = None
    ml_predict.load_models()
    print("SkyRate API ready.")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/satisfaction", response_model=PredictionResponse)
def predict_satisfaction(payload: PassengerInput, db: Session = Depends(get_db)):
    try:
        result = ml_predict.predict_one(payload.model_dump(), model_choice=payload.model_choice)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")

    ratings = [
        payload.seat_comfort, payload.food, payload.wifi, payload.cleanliness,
        payload.boarding, payload.baggage, payload.leg_room,
        payload.entertainment, payload.online_support,
    ]
    overall_rating = round(sum(ratings) / len(ratings), 2)
    delay = payload.departure_delay + payload.arrival_delay

    record = save_result(
        db,
        travel_class=payload.travel_class,
        flight_distance=payload.flight_distance,
        delay=delay,
        overall_rating=overall_rating,
        result=result["result"],
        model_used=result["model_used"],
    )
    result["saved_record_id"] = record.id
    return result


@app.post("/api/batch-predict")
async def batch_predict(file: UploadFile = File(...), model_choice: str = "rf", db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    contents = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {e}")

    try:
        out_df = ml_predict.predict_batch(df, model_choice=model_choice)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {e}")

    # persist each row as a satisfaction_results record
    for _, row in out_df.iterrows():
        ratings = [row[c] for c in ml_predict.RATING_COLS]
        overall_rating = round(float(sum(ratings)) / len(ratings), 2)
        delay = int(row["departure_delay"]) + int(row["arrival_delay"])
        save_result(
            db,
            travel_class=row["travel_class"],
            flight_distance=int(row["flight_distance"]),
            delay=delay,
            overall_rating=overall_rating,
            result=row["result"],
            model_used=model_choice,
        )

    summary = out_df["result"].value_counts().to_dict()
    return {
        "row_count": len(out_df),
        "summary": summary,
        "results": out_df.to_dict(orient="records"),
    }


@app.get("/api/dashboard-stats", response_model=DashboardStats)
def dashboard_stats(db: Session = Depends(get_db)):
    meta = ml_predict.get_metadata()
    distribution, total = get_distribution(db)
    return {
        "distribution": distribution,
        "total_predictions": total,
        "accuracies": meta["accuracies"],
        "confusion_matrix": meta["confusion_matrix"],
        "confusion_matrix_labels": meta["confusion_matrix_labels"],
        "rating_feature_importance": meta["rating_feature_importance"],
        "dataset_averages": meta["dataset_averages"],
        "dataset_distribution": meta["dataset_distribution"],
    }


# Serve the plain HTML/CSS/JS frontend. Registered AFTER the API routes
# above so /api/* always matches first.
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
