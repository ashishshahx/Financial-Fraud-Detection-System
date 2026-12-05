"""SQLite database connection and repository for fraud detection system."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    create_engine,
    select,
)
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.backend.config import get_settings


class Base(DeclarativeBase):
    """SQLAlchemy declarative base."""


class PredictionRecord(Base):
    """Stored prediction with optional reviewer feedback."""

    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    prediction_id = Column(String(64), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    label = Column(String(16), nullable=False)  # FRAUD / NOT_FRAUD
    probability = Column(Float, nullable=False)
    probability_pct = Column(Float, nullable=False)
    risk_score = Column(Integer, nullable=False)
    risk_category = Column(String(16), nullable=False)  # Low / Medium / High
    input_data = Column(Text, nullable=False)  # JSON string
    explanation = Column(Text, nullable=True)  # JSON string
    feedback_is_fraud = Column(Integer, nullable=True)  # 0/1/NULL
    feedback_notes = Column(Text, nullable=True)
    feedback_at = Column(DateTime, nullable=True)


def get_engine():
    """Create and return SQLAlchemy engine."""
    settings = get_settings()
    db_path = Path(settings.database_url.replace("sqlite:///", ""))
    db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False},
        echo=False,
    )
    return engine


def init_db() -> None:
    """Initialize database tables."""
    engine = get_engine()
    Base.metadata.create_all(engine)


def get_session() -> Session:
    """Get a new database session."""
    engine = get_engine()
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    return SessionLocal()


@contextmanager
def session_scope():
    """Provide a transactional scope around a series of operations."""
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


class PredictionRepository:
    """Repository for prediction CRUD operations."""

    def __init__(self, session: Optional[Session] = None):
        self._session = session
        self._owns_session = session is None
        if self._owns_session:
            self._session = get_session()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._owns_session:
            self._session.close()

    def save(
        self,
        prediction_id: str,
        label: str,
        probability: float,
        probability_pct: float,
        risk_score: int,
        risk_category: str,
        input_data: dict,
        explanation: Optional[dict] = None,
    ) -> PredictionRecord:
        """Save a prediction record."""
        record = PredictionRecord(
            prediction_id=prediction_id,
            label=label,
            probability=probability,
            probability_pct=probability_pct,
            risk_score=risk_score,
            risk_category=risk_category,
            input_data=json.dumps(input_data),
            explanation=json.dumps(explanation) if explanation else None,
        )
        self._session.add(record)
        self._session.flush()
        return record

    def get_by_id(self, prediction_id: str) -> Optional[PredictionRecord]:
        """Get prediction by ID."""
        return self._session.execute(
            select(PredictionRecord).where(PredictionRecord.prediction_id == prediction_id)
        ).scalar_one_or_none()

    def list_paginated(
        self, page: int = 1, page_size: int = 20
    ) -> tuple[list[PredictionRecord], int]:
        """List predictions with pagination (newest first)."""
        offset = (page - 1) * page_size
        total = self._session.execute(
            select(PredictionRecord).order_by(PredictionRecord.created_at.desc())
        ).scalars().all()
        total_count = len(total)

        items = self._session.execute(
            select(PredictionRecord)
            .order_by(PredictionRecord.created_at.desc())
            .offset(offset)
            .limit(page_size)
        ).scalars().all()

        return list(items), total_count

    def update_feedback(
        self,
        prediction_id: str,
        is_fraud: bool,
        notes: Optional[str] = None,
    ) -> Optional[PredictionRecord]:
        """Update reviewer feedback for a prediction."""
        record = self.get_by_id(prediction_id)
        if record:
            record.feedback_is_fraud = 1 if is_fraud else 0
            record.feedback_notes = notes
            record.feedback_at = datetime.utcnow()
            self._session.flush()
        return record