"""Configuration settings for the fraud detection backend."""

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        protected_namespaces=("settings_",),
    )

    # Application
    app_name: str = "AI Fraud Detection"
    app_env: str = "development"
    log_level: str = "INFO"

    # Frontend (Streamlit)
    frontend_api_base_url: str = "http://localhost:8000/api/v1"
    streamlit_server_port: int = 8501

    # Backend (FastAPI)
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    api_v1_prefix: str = "/api/v1"

    # Model artifacts
    model_path: Path = Field(default=Path("models/model.joblib"))
    preprocessor_path: Path = Field(default=Path("models/preprocessor.joblib"))
    model_metadata_path: Path = Field(default=Path("models/metadata.json"))

    # Model thresholds
    classification_threshold: float = 0.9818764925003052
    risk_low_max: int = 30
    risk_medium_max: int = 70

    # Database
    database_url: str = "sqlite:///./data/fraud_detection.db"

    # Batch processing limits
    max_csv_rows: int = 10000
    max_csv_file_size_mb: int = 10

    # SHAP
    shap_sample_size: int = 100
    enable_shap: bool = True


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()