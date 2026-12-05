"""FastAPI route definitions for the fraud detection API."""

import json
import logging
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse

from app.backend.config import get_settings
from app.backend.database import (
    PredictionRecord,
    PredictionRepository,
    init_db,
    session_scope,
)
from app.backend.schemas import (
    BatchPredictionResponse,
    BatchTransactionInput,
    ErrorResponse,
    FeedbackInput,
    FeedbackResponse,
    HealthResponse,
    HistoryItem,
    HistoryListResponse,
    PredictionResponse,
    TransactionInput,
)
from app.backend.services import (
    get_explanation_service,
    get_model_service,
    get_prediction_service,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")


def get_repository() -> PredictionRepository:
    """Dependency for database repository."""
    with session_scope() as session:
        yield PredictionRepository(session)


# Health check
@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    model_service = get_model_service()
    return HealthResponse(
        status="healthy" if model_service.is_loaded else "degraded",
        model_loaded=model_service.is_loaded,
        model_name=model_service.metadata.get("model_name") if model_service.is_loaded else None,
    )


# Single prediction
@router.post("/predict", response_model=PredictionResponse)
async def predict(
    transaction: TransactionInput,
    request: Request,
    save_history: bool = Query(default=False, description="Save prediction to history"),
    repo: PredictionRepository = Depends(get_repository),
):
    """
    Predict fraud probability for a single transaction.
    """
    model_service = get_model_service()
    if not model_service.is_loaded:
        raise HTTPException(status_code=503, detail="Model not loaded")

    prediction_service = get_prediction_service()
    explanation_service = get_explanation_service()

    # Convert to dict for prediction
    input_data = transaction.model_dump()

    # Make prediction
    result = prediction_service.predict_single(input_data)

    # Generate explanation if available
    explanation = None
    if explanation_service.is_available():
        exp_dict = explanation_service.explain(input_data)
        if exp_dict:
            from app.backend.schemas import Explanation, ExplanationFeature
            explanation = Explanation(
                base_value=exp_dict["base_value"],
                features=[
                    ExplanationFeature(feature=f["feature"], value=f["value"], contribution=f["contribution"])
                    for f in exp_dict["features"]
                ],
                note=exp_dict.get("note"),
            )

    # Save to history if requested
    prediction_id = None
    if save_history:
        prediction_id = str(uuid.uuid4())
        repo.save(
            prediction_id=prediction_id,
            label=result["label"],
            probability=result["probability"],
            probability_pct=result["probability_pct"],
            risk_score=result["risk_score"],
            risk_category=result["risk_category"],
            input_data=input_data,
            explanation=explanation.model_dump() if explanation else None,
        )

    return PredictionResponse(
        prediction_id=prediction_id,
        label=result["label"],
        probability=result["probability"],
        probability_pct=result["probability_pct"],
        risk_score=result["risk_score"],
        risk_category=result["risk_category"],
        explanation=explanation,
    )


# Batch prediction
@router.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(
    batch: BatchTransactionInput,
    request: Request,
    save_history: bool = Query(default=False, description="Save predictions to history"),
    repo: PredictionRepository = Depends(get_repository),
):
    """
    Predict fraud probability for multiple transactions.
    """
    model_service = get_model_service()
    if not model_service.is_loaded:
        raise HTTPException(status_code=503, detail="Model not loaded")

    prediction_service = get_prediction_service()

    # Make predictions
    input_list = [t.model_dump() for t in batch.transactions]
    results = prediction_service.predict_batch(input_list)

    # Build responses
    responses = []
    fraud_count = 0
    risk_counts = {"Low": 0, "Medium": 0, "High": 0}

    for i, result in enumerate(results):
        input_data = input_list[i]
        label = result["label"]
        if label == "FRAUD":
            fraud_count += 1
        risk_counts[result["risk_category"]] += 1

        prediction_id = None
        if save_history:
            prediction_id = str(uuid.uuid4())
            repo.save(
                prediction_id=prediction_id,
                label=result["label"],
                probability=result["probability"],
                probability_pct=result["probability_pct"],
                risk_score=result["risk_score"],
                risk_category=result["risk_category"],
                input_data=input_data,
                explanation=None,  # No explanations for batch to keep response fast
            )

        responses.append(
            PredictionResponse(
                prediction_id=prediction_id,
                label=result["label"],
                probability=result["probability"],
                probability_pct=result["probability_pct"],
                risk_score=result["risk_score"],
                risk_category=result["risk_category"],
                explanation=None,
            )
        )

    summary = {
        "total": len(results),
        "fraud": fraud_count,
        "not_fraud": len(results) - fraud_count,
        "by_risk_category": risk_counts,
    }

    return BatchPredictionResponse(results=responses, summary=summary)


# History
@router.get("/history", response_model=HistoryListResponse)
async def get_history(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    repo: PredictionRepository = Depends(get_repository),
):
    """
    Get paginated prediction history (newest first).
    """
    items, total = repo.list_paginated(page=page, page_size=page_size)

    history_items = []
    for item in items:
        history_items.append(
            HistoryItem(
                prediction_id=item.prediction_id,
                created_at=item.created_at.isoformat() if item.created_at else "",
                label=item.label,
                probability_pct=item.probability_pct,
                risk_score=item.risk_score,
                risk_category=item.risk_category,
                input_data=json.loads(item.input_data) if isinstance(item.input_data, str) else item.input_data,
            )
        )

    return HistoryListResponse(
        items=history_items,
        total=total,
        page=page,
        page_size=page_size,
    )


# Feedback
@router.post("/history/{prediction_id}/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    prediction_id: str,
    feedback: FeedbackInput,
    repo: PredictionRepository = Depends(get_repository),
):
    """
    Submit reviewer feedback for a prediction.
    """
    record = repo.update_feedback(
        prediction_id=prediction_id,
        is_fraud=feedback.is_fraud,
        notes=feedback.notes,
    )

    if not record:
        raise HTTPException(status_code=404, detail="Prediction not found")

    return FeedbackResponse(
        prediction_id=prediction_id,
        feedback_received=True,
        message="Feedback recorded successfully",
    )


