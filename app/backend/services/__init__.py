"""Business logic services for the fraud detection API."""

import json
import logging
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import joblib
import numpy as np
import pandas as pd

from app.backend.config import get_settings
from app.ml.preprocessing import FEATURE_COLUMNS, load_encoder, transform

logger = logging.getLogger(__name__)


@dataclass
class ModelArtifacts:
    """Loaded model artifacts."""

    model: Any
    encoder: Any
    metadata: dict
    feature_columns: list[str]
    threshold: float


class ModelService:
    """Service for loading and managing ML model artifacts."""

    def __init__(self):
        self._artifacts: Optional[ModelArtifacts] = None
        self._load_error: Optional[str] = None

    def load(self) -> None:
        """Load model artifacts from disk."""
        settings = get_settings()

        try:
            model = joblib.load(settings.model_path)
            encoder = load_encoder(settings.preprocessor_path)

            with open(settings.model_metadata_path, "r") as f:
                metadata = json.load(f)

            self._artifacts = ModelArtifacts(
                model=model,
                encoder=encoder,
                metadata=metadata,
                feature_columns=metadata.get("feature_columns", FEATURE_COLUMNS),
                threshold=metadata.get("decision_threshold", settings.classification_threshold),
            )
            self._load_error = None
            logger.info("Model artifacts loaded successfully")
        except Exception as e:
            self._load_error = str(e)
            logger.error(f"Failed to load model artifacts: {e}")
            raise

    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._artifacts is not None

    @property
    def load_error(self) -> Optional[str]:
        """Get load error if any."""
        return self._load_error

    @property
    def artifacts(self) -> ModelArtifacts:
        """Get loaded artifacts (raises if not loaded)."""
        if self._artifacts is None:
            raise RuntimeError("Model not loaded")
        return self._artifacts

    @property
    def model(self) -> Any:
        """Get loaded model."""
        return self.artifacts.model

    @property
    def encoder(self) -> Any:
        """Get loaded encoder."""
        return self.artifacts.encoder

    @property
    def threshold(self) -> float:
        """Get classification threshold."""
        return self.artifacts.threshold

    @property
    def metadata(self) -> dict:
        """Get model metadata."""
        return self.artifacts.metadata


class PredictionService:
    """Service for making fraud predictions with risk scoring."""

    def __init__(self, model_service: ModelService):
        self.model_service = model_service

    def predict_single(self, input_data: dict) -> dict:
        """
        Make a single prediction with risk scoring.

        Args:
            input_data: Dictionary with transaction fields

        Returns:
            Dictionary with prediction results
        """
        artifacts = self.model_service.artifacts

        # Create DataFrame from input
        df = pd.DataFrame([input_data])

        # Transform using shared preprocessing
        X = transform(df, artifacts.encoder)

        # Get probability
        prob = float(artifacts.model.predict_proba(X)[0, 1])

        # Determine label
        label = "FRAUD" if prob >= artifacts.threshold else "NOT_FRAUD"

        # Risk score (0-100)
        risk_score = int(round(prob * 100))

        # Risk category
        settings = get_settings()
        if risk_score <= settings.risk_low_max:
            risk_category = "Low"
        elif risk_score <= settings.risk_medium_max:
            risk_category = "Medium"
        else:
            risk_category = "High"

        return {
            "label": label,
            "probability": prob,
            "probability_pct": prob * 100,
            "risk_score": risk_score,
            "risk_category": risk_category,
        }

    def predict_batch(self, inputs: list[dict]) -> list[dict]:
        """
        Make batch predictions.

        Args:
            inputs: List of transaction dictionaries

        Returns:
            List of prediction result dictionaries
        """
        return [self.predict_single(item) for item in inputs]


class ExplanationService:
    """Service for generating SHAP explanations."""

    def __init__(self, model_service: ModelService):
        self.model_service = model_service
        self._explainer = None
        self._init_error: Optional[str] = None

    def initialize(self) -> None:
        """Initialize SHAP explainer."""
        settings = get_settings()
        if not settings.enable_shap:
            self._init_error = "SHAP disabled in configuration"
            return

        try:
            import shap

            artifacts = self.model_service.artifacts
            # Use TreeExplainer for XGBoost
            self._explainer = shap.TreeExplainer(artifacts.model)
            self._init_error = None
            logger.info("SHAP explainer initialized")
        except Exception as e:
            self._init_error = f"SHAP initialization failed: {e}"
            logger.warning(self._init_error)

    def is_available(self) -> bool:
        """Check if SHAP is available."""
        return self._explainer is not None

    def explain(self, input_data: dict) -> Optional[dict]:
        """
        Generate SHAP explanation for a single prediction.

        Args:
            input_data: Transaction data dictionary

        Returns:
            Explanation dictionary or None if unavailable
        """
        if not self.is_available():
            return {
                "base_value": 0.0,
                "features": [],
                "note": self._init_error or "SHAP explainer not initialized",
            }

        try:
            artifacts = self.model_service.artifacts

            # Transform input
            df = pd.DataFrame([input_data])
            X = transform(df, artifacts.encoder)

            # Get SHAP values
            shap_values = self._explainer.shap_values(X)

            # For binary classification, shap_values[1] is the positive class
            if isinstance(shap_values, list):
                shap_values = shap_values[1]

            base_value = float(self._explainer.expected_value)
            if isinstance(base_value, np.ndarray):
                base_value = float(base_value[1]) if len(base_value) > 1 else float(base_value[0])

            # Get feature names and values
            feature_names = artifacts.feature_columns
            feature_values = X[0]

            # Build feature contributions
            contributions = []
            for i, (name, value, contrib) in enumerate(zip(feature_names, feature_values, shap_values[0])):
                contributions.append({
                    "feature": name,
                    "value": float(value),
                    "contribution": float(contrib),
                })

            # Sort by absolute contribution (descending)
            contributions.sort(key=lambda x: abs(x["contribution"]), reverse=True)

            return {
                "base_value": base_value,
                "features": contributions,
                "note": None,
            }
        except Exception as e:
            logger.warning(f"SHAP explanation failed: {e}")
            return {
                "base_value": 0.0,
                "features": [],
                "note": f"Explanation generation failed: {e}",
            }


# Singleton instances
_model_service: Optional[ModelService] = None
_prediction_service: Optional[PredictionService] = None
_explanation_service: Optional[ExplanationService] = None


def get_model_service() -> ModelService:
    """Get or create model service singleton."""
    global _model_service
    if _model_service is None:
        _model_service = ModelService()
        _model_service.load()
    return _model_service


def get_prediction_service() -> PredictionService:
    """Get or create prediction service singleton."""
    global _prediction_service
    if _prediction_service is None:
        _prediction_service = PredictionService(get_model_service())
    return _prediction_service


def get_explanation_service() -> ExplanationService:
    """Get or create explanation service singleton."""
    global _explanation_service
    if _explanation_service is None:
        _explanation_service = ExplanationService(get_model_service())
        _explanation_service.initialize()
    return _explanation_service