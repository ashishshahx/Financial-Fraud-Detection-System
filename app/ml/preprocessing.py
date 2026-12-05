"""Shared PaySim feature preprocessing — single source of truth for training and inference.

Implements docs/FEATURE_CONTRACT.md v1.0 (approved Phase 1):

- 6 raw inputs -> 10-column model matrix: ``type`` one-hot (alphabetical order,
  drop none) followed by the 5 continuous features in contract order.
- Strict validation at trust boundaries: missing / non-numeric / negative /
  unknown type -> PreprocessingError (the API layer maps this to 4xx).
- No imputation, no derived features; ``step`` / ``nameOrig`` / ``nameDest`` /
  ``isFlaggedFraud`` / ``isFraud`` are never model inputs.
- No scaler: XGBoost is scale-invariant, so the shared matrix is unscaled. The
  Logistic Regression baseline in training/train.py wraps its own
  StandardScaler in a Pipeline (fit on training data only).
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder

# Contract constants — MUST match docs/FEATURE_CONTRACT.md v1.0 exactly.
VALID_TYPES = ["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"]
TYPE_ONE_HOT_ORDER = sorted(VALID_TYPES)  # alphabetical, drop none
CONTINUOUS_FEATURES = [
    "amount",
    "oldbalanceOrg",
    "newbalanceOrig",
    "oldbalanceDest",
    "newbalanceDest",
]
REQUIRED_COLUMNS = ["type"] + CONTINUOUS_FEATURES
# Final model matrix column order (10 columns).
FEATURE_COLUMNS = [f"type_{t}" for t in TYPE_ONE_HOT_ORDER] + CONTINUOUS_FEATURES


class PreprocessingError(ValueError):
    """Input data failed contract validation (user error — mapped to 4xx)."""


def get_feature_names() -> list[str]:
    """Return the exact model-matrix column names in contract order."""
    return FEATURE_COLUMNS.copy()


def validate_input(df: pd.DataFrame) -> None:
    """Validate that ``df`` carries the 6 contract inputs with legal values.

    Extra columns (e.g. ``step``, ``isFraud`` during training) are ignored.

    Raises:
        PreprocessingError: on missing columns, unknown ``type``, missing /
            non-numeric / infinite / negative continuous values.
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise PreprocessingError(f"Missing required columns: {missing}")

    invalid = df.loc[~df["type"].isin(VALID_TYPES), "type"].unique()
    if len(invalid):
        raise PreprocessingError(
            f"Invalid transaction type(s): {sorted(map(str, invalid))}. "
            f"Valid types: {VALID_TYPES}"
        )

    for col in CONTINUOUS_FEATURES:
        numeric = pd.to_numeric(df[col], errors="coerce")
        n_bad = int((~np.isfinite(numeric.to_numpy(dtype=np.float64))).sum())
        if n_bad:
            raise PreprocessingError(
                f"Column {col}: {n_bad} missing, non-numeric, or infinite "
                f"value(s); all must be finite floats >= 0"
            )
        n_neg = int((numeric < 0).sum())
        if n_neg:
            raise PreprocessingError(
                f"Column {col}: {n_neg} negative value(s); must be >= 0"
            )


def fit_encoder(df: pd.DataFrame) -> OneHotEncoder:
    """Fit the one-hot encoder on training data ONLY (no leakage discipline).

    Args:
        df: Training DataFrame; must pass :func:`validate_input`.

    Returns:
        Fitted OneHotEncoder with fixed alphabetical categories.
    """
    validate_input(df)
    encoder = OneHotEncoder(
        categories=[TYPE_ONE_HOT_ORDER],
        sparse_output=False,
        handle_unknown="error",  # second safety net behind validate_input
        dtype=np.float32,
    )
    encoder.fit(df[["type"]])
    return encoder


def transform(df: pd.DataFrame, encoder: OneHotEncoder) -> np.ndarray:
    """Transform validated rows into the contract 10-column feature matrix.

    Args:
        df: DataFrame with the 6 contract inputs (validated here).
        encoder: Encoder returned by :func:`fit_encoder` / :func:`load_encoder`.

    Returns:
        float32 array of shape (n_rows, 10) in FEATURE_COLUMNS order.
    """
    validate_input(df)
    type_onehot = encoder.transform(df[["type"]])
    continuous = df[CONTINUOUS_FEATURES].to_numpy(dtype=np.float32)
    X = np.hstack([type_onehot, continuous]).astype(np.float32, copy=False)
    if X.shape[1] != len(FEATURE_COLUMNS):
        # Guards the exact-order invariant if contract constants ever drift.
        raise RuntimeError(
            f"Feature matrix has {X.shape[1]} columns, expected "
            f"{len(FEATURE_COLUMNS)} — check FEATURE_CONTRACT.md constants."
        )
    return X


def save_encoder(encoder: OneHotEncoder, path: Path | str) -> None:
    """Persist the fitted encoder (saved as ``models/preprocessor.joblib``)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(encoder, path)


# Security note: joblib deserialization here is safe by design — artifacts under
# models/ are written only by this project's own training scripts, never accepted
# from untrusted sources.
def load_encoder(path: Path | str) -> OneHotEncoder:
    """Load a fitted encoder saved by :func:`save_encoder`."""
    return joblib.load(path)
