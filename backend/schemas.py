from pydantic import BaseModel, Field
from typing import Literal, Dict, List, Optional


class PassengerInput(BaseModel):
    model_config = {"protected_namespaces": ()}
    customer_type: Literal["Loyal Customer", "Disloyal Customer"]
    travel_type: Literal["Business", "Personal"]
    travel_class: Literal["Business", "Eco", "Eco Plus"]
    flight_distance: int = Field(..., ge=0, le=15000)
    departure_delay: int = Field(..., ge=0, le=2000)
    arrival_delay: int = Field(..., ge=0, le=2000)

    seat_comfort: int = Field(..., ge=1, le=5)
    food: int = Field(..., ge=1, le=5)
    wifi: int = Field(..., ge=1, le=5)
    cleanliness: int = Field(..., ge=1, le=5)
    boarding: int = Field(..., ge=1, le=5)
    baggage: int = Field(..., ge=1, le=5)
    leg_room: int = Field(..., ge=1, le=5)
    entertainment: int = Field(..., ge=1, le=5)
    online_support: int = Field(..., ge=1, le=5)

    model_choice: Literal["rf", "gb", "svm"] = "rf"


class BenchmarkItem(BaseModel):
    feature: str
    your_score: float
    average_score: float


class RadarItem(BaseModel):
    feature: str
    rating: float


class FeatureImportanceItem(BaseModel):
    feature: str
    importance: float


class PainPoint(BaseModel):
    feature: str
    rating: int


class PredictionResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    result: str
    probability: Dict[str, float]
    confidence: float
    feature_importance: List[FeatureImportanceItem]
    pain_point: PainPoint
    benchmark_comparison: List[BenchmarkItem]
    radar_data: List[RadarItem]
    model_used: str
    saved_record_id: Optional[int] = None


class DashboardStats(BaseModel):
    distribution: Dict[str, int]
    total_predictions: int
    accuracies: Dict[str, float]
    confusion_matrix: List[List[int]]
    confusion_matrix_labels: List[str]
    rating_feature_importance: Dict[str, float]
    dataset_averages: Dict[str, float]
    dataset_distribution: Dict[str, int]
