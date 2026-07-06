# ✈ SkyRate — Airline Passenger Satisfaction Classifier

SkyRate predicts whether an airline passenger is **Satisfied**, **Neutral**, or
**Dissatisfied**, based on their flight details and service ratings. It's a
fully local project — no Vercel, no TypeScript, no build step.

- **Backend:** Python (FastAPI) — also serves the frontend, so one command runs everything
- **Frontend:** plain HTML / CSS / JavaScript (no framework, no TypeScript)
- **ML:** Random Forest (primary) + Gradient Boosting + SVM, tuned with GridSearchCV
- **Database:** PostgreSQL via Neon (or local SQLite out of the box, zero config)

---

## 1. Project structure

```
SkyRate/
├── backend/
│   ├── main.py                 # FastAPI app — run this. Serves API + frontend.
│   ├── database.py             # SQLAlchemy models (Neon Postgres / SQLite)
│   ├── schemas.py              # Pydantic request/response models
│   ├── requirements.txt
│   ├── .env                    # DB connection string (edit this for Neon)
│   ├── .env.example
│   ├── data/
│   │   ├── generate_dataset.py # Synthetic Kaggle-style dataset generator
│   │   ├── sample_batch.csv    # Sample file for testing batch upload
│   │   └── airline_satisfaction.csv   # auto-generated on first run
│   └── ml/
│       ├── train_model.py      # Trains RF + GB + SVM with GridSearchCV
│       ├── predict.py          # Loads models, runs predictions
│       └── saved/              # auto-generated: *.joblib + metadata.json
│
├── frontend/
│   ├── index.html              # Prediction form + result (boarding pass, radar chart)
│   ├── dashboard.html          # Distribution pie, feature importance, confusion matrix
│   ├── batch.html              # CSV batch upload
│   ├── css/style.css
│   └── js/
│       ├── config.js
│       ├── api.js
│       ├── starRating.js       # ★ star rating component
│       ├── radar.js            # Recharts-style radar chart (via Chart.js)
│       ├── charts.js           # pie / bar / confusion-matrix heatmap
│       ├── main.js             # prediction page logic
│       ├── dashboard.js
│       └── batch.js
│
├── .gitignore
└── README.md
```

> Note on the radar/chart library: the brief mentioned Recharts, which is a
> React library — but since this build intentionally has **no
> React/TypeScript/build step**, the spider-web radar chart, pie chart, and
> bar chart are built with **Chart.js** (loaded from a CDN, no install
> needed), which produces the same visual result in plain HTML/JS.

---

## 2. Run it locally (single command)

```bash
cd backend
pip install -r requirements.txt --break-system-packages   # (drop the flag on Windows/venv)
python main.py
```

Then open your browser at **http://localhost:8000**

That's it. `main.py`:
1. Starts FastAPI on `0.0.0.0:8000` with `uvicorn.run("main:app", ..., reload=True)`
2. On first run, since there's no trained model yet, it **automatically**:
   - generates a synthetic Kaggle-style dataset (`data/generate_dataset.py`)
   - trains Random Forest, Gradient Boosting, and SVM with `GridSearchCV`
   - saves the models + metadata to `ml/saved/`
   (takes ~15-30 seconds, one time only)
3. Serves the plain HTML/CSS/JS frontend directly — no separate frontend server needed

If you ever want to force a full retrain (e.g. after dropping in the real
Kaggle dataset), just delete the `backend/ml/saved/` folder contents and
restart `python main.py`.

### Using the real Kaggle dataset instead of the synthetic one

Download "Airline Passenger Satisfaction" from Kaggle, then map its columns
to match `backend/data/airline_satisfaction.csv`'s schema:

```
customer_type, travel_type, travel_class, flight_distance,
departure_delay, arrival_delay,
seat_comfort, food, wifi, cleanliness, boarding, baggage,
leg_room, entertainment, online_support,
satisfaction   (values: Satisfied / Neutral / Dissatisfied)
```

Drop the mapped CSV in as `backend/data/airline_satisfaction.csv`, delete
`backend/ml/saved/*`, and restart the server to retrain on real data.

---

## 3. Using Neon PostgreSQL instead of local SQLite

By default SkyRate uses a local SQLite file (`backend/skyrate.db`) so it
works with zero setup. To use Neon:

1. Create a free project at [neon.tech](https://neon.tech)
2. Copy your connection string from the Neon dashboard
3. Edit `backend/.env`:

   ```
   DATABASE_URL=postgresql://<user>:<password>@<your-host>.neon.tech/<dbname>?sslmode=require
   ```
4. Restart `python main.py` — the `satisfaction_results` table is created
   automatically on startup.

**Table schema (`satisfaction_results`):**

| column           | type      |
|------------------|-----------|
| id               | integer, PK |
| travel_class     | string    |
| flight_distance  | integer   |
| delay            | integer (departure_delay + arrival_delay) |
| overall_rating   | float (mean of the 9 service ratings) |
| result           | string (Satisfied / Neutral / Dissatisfied) |
| model_used       | string (rf / gb / svm) |
| created_at       | timestamp |

---

## 4. API reference

### `POST /api/satisfaction`
Predicts a single passenger's satisfaction.

**Request body:**
```json
{
  "customer_type": "Loyal Customer",
  "travel_type": "Business",
  "travel_class": "Eco",
  "flight_distance": 1200,
  "departure_delay": 15,
  "arrival_delay": 20,
  "seat_comfort": 4, "food": 3, "wifi": 2, "cleanliness": 4,
  "boarding": 3, "baggage": 4, "leg_room": 3,
  "entertainment": 3, "online_support": 3,
  "model_choice": "rf"
}
```

**Response:**
```json
{
  "result": "Neutral",
  "probability": { "Satisfied": 0.5, "Neutral": 84.49, "Dissatisfied": 15.01 },
  "confidence": 84.49,
  "feature_importance": [{ "feature": "wifi", "importance": 0.1478 }, ...],
  "pain_point": { "feature": "wifi", "rating": 2 },
  "benchmark_comparison": [{ "feature": "wifi", "your_score": 2, "average_score": 3.58 }, ...],
  "radar_data": [{ "feature": "wifi", "rating": 2 }, ...],
  "model_used": "rf",
  "saved_record_id": 1
}
```

### `POST /api/batch-predict`
Multipart form upload. Field name: `file` (a `.csv`). Optional query param
`model_choice` (`rf` / `gb` / `svm`, default `rf`). See
`backend/data/sample_batch.csv` for the required columns.

### `GET /api/dashboard-stats`
Returns live prediction distribution, model accuracies, confusion matrix,
feature importance, and dataset averages — powers `dashboard.html`.

---

## 5. Pushing to GitHub

```bash
cd SkyRate
git init
git add .
git commit -m "SkyRate: Airline Passenger Satisfaction Classifier"
git branch -M main
git remote add origin https://github.com/Hassan141998/SkyRate-Airline-Passenger-Satisfaction-Classifier.git
git push -u origin main
```

`.env`, the trained model files, and the generated dataset are all
git-ignored (see `.gitignore`) — they're recreated automatically the first
time anyone runs `python main.py`, so the repo stays small and clean.

Anyone who clones the repo just runs the two commands from **Section 2**
and the whole app works locally — no Vercel, no other setup required.

---

## 6. Tech stack summary

| Layer     | Technology |
|-----------|------------|
| Frontend  | HTML5, CSS3, vanilla JavaScript, Chart.js (CDN) |
| Backend   | FastAPI (Python), served with Uvicorn |
| ML        | scikit-learn — RandomForestClassifier, GradientBoostingClassifier, SVC, GridSearchCV |
| Database  | PostgreSQL (Neon) or local SQLite fallback, via SQLAlchemy |
| Fonts     | Bebas Neue (display) + Source Sans Pro (body), via Google Fonts |
| Palette   | Deep sky navy `#001f3f` · Cloud white `#f7f9fc` · Gold `#ffc300` |

Enjoy! 🛫
