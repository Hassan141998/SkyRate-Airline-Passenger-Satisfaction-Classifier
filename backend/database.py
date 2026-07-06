"""
SkyRate - Database
-------------------
Uses SQLAlchemy. Reads DATABASE_URL from .env (point this at your Neon
Postgres connection string). If DATABASE_URL is not set, falls back to a
local SQLite file (skyrate.db) so the project runs out of the box with
zero configuration.
"""
import os
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./skyrate.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class SatisfactionResult(Base):
    __tablename__ = "satisfaction_results"

    id = Column(Integer, primary_key=True, index=True)
    travel_class = Column(String, nullable=False)
    flight_distance = Column(Integer, nullable=False)
    delay = Column(Integer, nullable=False)          # departure_delay + arrival_delay
    overall_rating = Column(Float, nullable=False)   # mean of the 9 service ratings
    result = Column(String, nullable=False)          # Satisfied / Neutral / Dissatisfied
    model_used = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def save_result(db, travel_class, flight_distance, delay, overall_rating, result, model_used):
    record = SatisfactionResult(
        travel_class=travel_class,
        flight_distance=flight_distance,
        delay=delay,
        overall_rating=overall_rating,
        result=result,
        model_used=model_used,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_distribution(db):
    rows = db.query(SatisfactionResult.result).all()
    counts = {"Satisfied": 0, "Neutral": 0, "Dissatisfied": 0}
    for (r,) in rows:
        counts[r] = counts.get(r, 0) + 1
    return counts, len(rows)
