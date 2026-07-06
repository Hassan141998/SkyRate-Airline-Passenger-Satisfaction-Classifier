"""
SkyRate - Dataset Generator
----------------------------
Generates a synthetic dataset shaped like the Kaggle "Airline Passenger
Satisfaction" dataset, using the exact fields SkyRate collects from users.

If you have downloaded the real Kaggle dataset, you can instead map its
columns to this schema and drop it in as `airline_satisfaction.csv` in
this folder - train_model.py only cares about the column names below.

Columns:
customer_type, travel_type, travel_class, flight_distance,
departure_delay, arrival_delay,
seat_comfort, food, wifi, cleanliness, boarding, baggage,
leg_room, entertainment, online_support,
satisfaction   (Satisfied / Neutral / Dissatisfied)
"""
import numpy as np
import pandas as pd
import os

RATING_COLS = [
    "seat_comfort", "food", "wifi", "cleanliness", "boarding",
    "baggage", "leg_room", "entertainment", "online_support",
]

# Weights used only to *simulate* realistic labels - the model learns
# its own weights from the data via GridSearchCV, it does not see these.
_SIM_WEIGHTS = {
    "seat_comfort": 1.0, "food": 0.7, "wifi": 1.3, "cleanliness": 1.1,
    "boarding": 0.9, "baggage": 0.8, "leg_room": 1.0, "entertainment": 0.8,
    "online_support": 1.0,
}


def generate(n_rows: int = 6000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    customer_type = rng.choice(["Loyal Customer", "Disloyal Customer"], n_rows, p=[0.75, 0.25])
    travel_type = rng.choice(["Business", "Personal"], n_rows, p=[0.6, 0.4])
    travel_class = rng.choice(["Business", "Eco", "Eco Plus"], n_rows, p=[0.35, 0.45, 0.2])
    flight_distance = rng.integers(80, 4800, n_rows)

    # delays: mostly small, occasionally large (exponential-ish)
    departure_delay = np.clip(rng.exponential(18, n_rows).astype(int), 0, 600)
    arrival_delay = np.clip(
        departure_delay + rng.normal(0, 8, n_rows).astype(int), 0, 650
    )

    data = {
        "customer_type": customer_type,
        "travel_type": travel_type,
        "travel_class": travel_class,
        "flight_distance": flight_distance,
        "departure_delay": departure_delay,
        "arrival_delay": arrival_delay,
    }

    # Ratings: business class / loyal customers skew slightly happier
    class_bonus = np.where(travel_class == "Business", 0.6,
                   np.where(travel_class == "Eco Plus", 0.2, 0.0))
    loyalty_bonus = np.where(customer_type == "Loyal Customer", 0.4, 0.0)

    for col in RATING_COLS:
        base = rng.normal(3.1 + class_bonus + loyalty_bonus, 1.0, n_rows)
        data[col] = np.clip(np.round(base), 1, 5).astype(int)

    df = pd.DataFrame(data)

    # Simulated satisfaction score
    weighted = sum(df[c] * w for c, w in _SIM_WEIGHTS.items()) / sum(_SIM_WEIGHTS.values())
    score = (weighted - 1) / 4 * 100  # scale to 0-100
    delay_penalty = np.clip((df["departure_delay"] + df["arrival_delay"]) / 8, 0, 35)
    score = score - delay_penalty
    score = score + rng.normal(0, 6, n_rows)  # noise

    satisfaction = np.where(score >= 70, "Satisfied",
                    np.where(score >= 45, "Neutral", "Dissatisfied"))
    df["satisfaction"] = satisfaction

    return df


if __name__ == "__main__":
    out_path = os.path.join(os.path.dirname(__file__), "airline_satisfaction.csv")
    df = generate()
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} rows -> {out_path}")
    print(df["satisfaction"].value_counts())
