"""Pydantic request/response schemas for the fraud detection API."""

from enum import Enum
from typing import Annotated, Optional

from pydantic import BaseModel, Field, field_validator


class TransactionType(str, Enum):
    """Supported PaySim transaction types."""

    PAYMENT = "PAYMENT"
    TRANSFER = "TRANSFER"
    CASH_OUT = "CASH_OUT"
    DEBIT = "DEBIT"
    CASH_IN = "CASH_IN"


class RiskCategory(str, Enum):
    """Risk score categories."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class PredictionLabel(str, Enum):
    """Prediction labels."""

    FRAUD = "FRAUD"
    NOT_FRAUD = "NOT_FRAUD"


class TransactionInput(BaseModel):
    """Single transaction input for prediction."""

    type: TransactionType = Field(
        ...,
        description="Transaction type",
        examples=["TRANSFER"],
    )
    amount: Annotated[float, Field(gt=0, description="Transaction amount")]
    oldbalanceOrg: Annotated[float, Field(ge=0, description="Origin account balance before transaction")]
    newbalanceOrig: Annotated[float, Field(ge=0, description="Origin account balance after transaction")]
    oldbalanceDest: Annotated[float, Field(ge=0, description="Destination account balance before transaction")]
    newbalanceDest: Annotated[float, Field(ge=0, description="Destination account balance after transaction")]

    @field_validator("newbalanceOrig", "newbalanceDest", mode="after")
    @classmethod
    def validate_balances_not_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Balance cannot be negative")
        return v


class BatchTransactionInput(BaseModel):
    """Batch transaction input for CSV upload."""

    transactions: Annotated[list[TransactionInput], Field(min_length=1, max_length=10000)]


class ExplanationFeature(BaseModel):
    """Single feature contribution in SHAP explanation."""

    feature: str = Field(..., description="Feature name")
    value: float = Field(..., description="Feature value for this transaction")
    contribution: float = Field(..., description="SHAP contribution (positive = pushes toward fraud)")


class Explanation(BaseModel):
    """SHAP explanation for a prediction."""

    base_value: float = Field(..., description="Model base value (expected probability)")
    features: list[ExplanationFeature] = Field(
        default_factory=list,
        description="Top contributing features sorted by absolute contribution",
    )
    note: Optional[str] = Field(
        default=None,
        description="Optional note if explanation generation had issues",
    )


class PredictionResponse(BaseModel):
    """Single prediction response."""

    prediction_id: Optional[str] = Field(default=None, description="Database ID if saved")
    label: PredictionLabel = Field(..., description="FRAUD or NOT_FRAUD")
    probability: Annotated[float, Field(ge=0, le=1, description="Fraud probability")]
    probability_pct: Annotated[float, Field(ge=0, le=100, description="Fraud probability as percentage")]
    risk_score: Annotated[int, Field(ge=0, le=100, description="Risk score 0-100")]
    risk_category: RiskCategory = Field(..., description="Risk category: Low/Medium/High")
    explanation: Optional[Explanation] = Field(default=None, description="SHAP explanation if available")


class BatchPredictionResponse(BaseModel):
    """Batch prediction response."""

    results: list[PredictionResponse] = Field(..., description="Prediction for each input row")
    summary: dict = Field(..., description="Summary counts: total, fraud, not_fraud, by risk category")


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Service status: healthy/degraded")
    model_loaded: bool = Field(..., description="Whether model artifacts are loaded")
    model_name: Optional[str] = Field(default=None, description="Loaded model name")
    version: str = Field(default="1.0.0", description="API version")


class ErrorResponse(BaseModel):
    """Error response format."""

    detail: str = Field(..., description="Human-readable error message")
    error_code: Optional[str] = Field(default=None, description="Machine-readable error code")
    field_errors: Optional[dict[str, list[str]]] = Field(
        default=None, description="Validation errors by field"
    )


class HistoryItem(BaseModel):
    """Transaction history item."""

    prediction_id: str = Field(..., description="Unique prediction identifier")
    created_at: str = Field(..., description="ISO timestamp")
    label: PredictionLabel
    probability_pct: float
    risk_score: int
    risk_category: RiskCategory
    input_data: dict = Field(..., description="Original input transaction")


class HistoryListResponse(BaseModel):
    """Paginated history list response."""

    items: list[HistoryItem]
    total: int
    page: int
    page_size: int


class FeedbackInput(BaseModel):
    """Reviewer feedback on a prediction."""

    is_fraud: bool = Field(..., description="Reviewer's fraud determination")
    notes: Optional[str] = Field(default=None, max_length=500, description="Optional reviewer notes")


class FeedbackResponse(BaseModel):
    """Feedback update response."""

    prediction_id: str
    feedback_received: bool
    message: str