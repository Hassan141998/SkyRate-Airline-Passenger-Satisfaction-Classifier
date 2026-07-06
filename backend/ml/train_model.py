"""
SkyRate - Model Training
-------------------------
Trains three classifiers (Random Forest, Gradient Boosting, SVM) using
GridSearchCV on the airline satisfaction dataset, then saves:

  ml/saved/rf_model.joblib     <- primary model used by the API
  ml/saved/gb_model.joblib
  ml/saved/svm_model.joblib
  ml/saved/metadata.json       <- feature importance, confusion matrix,
                                   accuracies, dataset averages, labels

Run directly:  python ml/train_model.py
"""
import os
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, confusion_matrix

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "airline_satisfaction.csv")
SAVE_DIR = os.path.join(BASE_DIR, "ml", "saved")

CATEGORICAL_COLS = ["customer_type", "travel_type", "travel_class"]
NUMERIC_COLS = ["flight_distance", "departure_delay", "arrival_delay"]
RATING_COLS = [
    "seat_comfort", "food", "wifi", "cleanliness", "boarding",
    "baggage", "leg_room", "entertainment", "online_support",
]
FEATURE_COLS = CATEGORICAL_COLS + NUMERIC_COLS + RATING_COLS
TARGET_COL = "satisfaction"
CLASS_LABELS = ["Dissatisfied", "Neutral", "Satisfied"]


def build_preprocessor():
    return ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_COLS),
            ("num", StandardScaler(), NUMERIC_COLS + RATING_COLS),
        ]
    )


def train():
    if not os.path.exists(DATA_PATH):
        from data.generate_dataset import generate
        df = generate()
        df.to_csv(DATA_PATH, index=False)
    else:
        df = pd.read_csv(DATA_PATH)

    os.makedirs(SAVE_DIR, exist_ok=True)

    X = df[FEATURE_COLS]
    y = df[TARGET_COL]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    results = {}
    trained_models = {}

    # ---------------- Random Forest (primary) ----------------
    rf_pipe = Pipeline([
        ("prep", build_preprocessor()),
        ("clf", RandomForestClassifier(random_state=42)),
    ])
    rf_grid = GridSearchCV(
        rf_pipe,
        param_grid={
            "clf__n_estimators": [100, 200],
            "clf__max_depth": [10, 20, None],
        },
        cv=3, n_jobs=-1, scoring="accuracy",
    )
    rf_grid.fit(X_train, y_train)
    trained_models["rf"] = rf_grid.best_estimator_

    # ---------------- Gradient Boosting ----------------
    gb_pipe = Pipeline([
        ("prep", build_preprocessor()),
        ("clf", GradientBoostingClassifier(random_state=42)),
    ])
    gb_grid = GridSearchCV(
        gb_pipe,
        param_grid={
            "clf__n_estimators": [100, 150],
            "clf__learning_rate": [0.05, 0.1],
        },
        cv=3, n_jobs=-1, scoring="accuracy",
    )
    gb_grid.fit(X_train, y_train)
    trained_models["gb"] = gb_grid.best_estimator_

    # ---------------- SVM ----------------
    svm_pipe = Pipeline([
        ("prep", build_preprocessor()),
        ("clf", SVC(probability=True, random_state=42)),
    ])
    svm_grid = GridSearchCV(
        svm_pipe,
        param_grid={
            "clf__C": [1, 10],
            "clf__kernel": ["rbf"],
        },
        cv=3, n_jobs=-1, scoring="accuracy",
    )
    svm_grid.fit(X_train, y_train)
    trained_models["svm"] = svm_grid.best_estimator_

    # ---------------- Evaluate + save ----------------
    for name, model in trained_models.items():
        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        results[name] = round(float(acc), 4)
        joblib.dump(model, os.path.join(SAVE_DIR, f"{name}_model.joblib"))
        print(f"{name.upper()} accuracy: {acc:.4f}  best_params: "
              f"{ {'rf': rf_grid, 'gb': gb_grid, 'svm': svm_grid}[name].best_params_ }")

    # Confusion matrix + feature importance from RF (primary model)
    rf_model = trained_models["rf"]
    rf_preds = rf_model.predict(X_test)
    cm = confusion_matrix(y_test, rf_preds, labels=CLASS_LABELS).tolist()

    # Map RF feature_importances_ back to rating columns (readable names)
    prep = rf_model.named_steps["prep"]
    feature_names = list(prep.get_feature_names_out())
    importances = rf_model.named_steps["clf"].feature_importances_
    importance_map = dict(zip(feature_names, importances))

    rating_importance = {}
    for col in RATING_COLS:
        key = f"num__{col}"
        rating_importance[col] = float(importance_map.get(key, 0.0))
    # normalize rating importances to sum to 1 for readability
    total = sum(rating_importance.values()) or 1.0
    rating_importance = {k: round(v / total, 4) for k, v in rating_importance.items()}

    dataset_averages = {col: round(float(df[col].mean()), 2) for col in RATING_COLS}
    dataset_averages["flight_distance"] = round(float(df["flight_distance"].mean()), 1)
    dataset_averages["departure_delay"] = round(float(df["departure_delay"].mean()), 1)
    dataset_averages["arrival_delay"] = round(float(df["arrival_delay"].mean()), 1)

    distribution = df[TARGET_COL].value_counts().to_dict()

    metadata = {
        "class_labels": CLASS_LABELS,
        "accuracies": results,
        "confusion_matrix": cm,
        "confusion_matrix_labels": CLASS_LABELS,
        "rating_feature_importance": rating_importance,
        "dataset_averages": dataset_averages,
        "dataset_distribution": distribution,
        "rating_cols": RATING_COLS,
        "categorical_cols": CATEGORICAL_COLS,
        "numeric_cols": NUMERIC_COLS,
    }

    with open(os.path.join(SAVE_DIR, "metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)

    print("\nSaved models + metadata to", SAVE_DIR)
    return metadata


if __name__ == "__main__":
    import sys
    sys.path.insert(0, BASE_DIR)
    train()
