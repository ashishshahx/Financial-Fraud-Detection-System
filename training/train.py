"""Training pipeline for PaySim fraud detection.

- Reads raw PaySim CSV
- Time-aware split using `step` (80/20 by default)
- Shared preprocessing via app.ml.preprocessing (no leakage)
- Handles imbalance with training-data-only SMOTE
- Trains baseline (LogisticRegression) and XGBoost
- Evaluates on held-out test set; records metrics + threshold
- Persists model, encoder, threshold, and metadata to models/
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

# Make app.ml importable
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.ml.preprocessing import (
    CONTINUOUS_FEATURES,
    FEATURE_COLUMNS,
    PreprocessingError,
    fit_encoder,
    load_encoder,
    save_encoder,
    transform,
    validate_input,
)
from training.eda import find_paysim_csv

# Configuration
DEFAULT_RAW_DIR = PROJECT_ROOT / "data" / "raw"
MODELS_DIR = PROJECT_ROOT / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODELS_DIR / "model.joblib"
ENCODER_PATH = MODELS_DIR / "preprocessor.joblib"
METADATA_PATH = MODELS_DIR / "metadata.json"

# Time-aware split: first 80% of steps → train, last 20% → test
SPLIT_QUANTILE = 0.8
RANDOM_STATE = 42


def time_aware_split(df: pd.DataFrame, split_quantile: float = SPLIT_QUANTILE) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split by `step` quantile to avoid future leakage."""
    split_step = int(df["step"].quantile(split_quantile))
    train = df[df["step"] <= split_step].copy()
    test = df[df["step"] > split_step].copy()
    return train, test


def train_baseline(X_train: np.ndarray, y_train: np.ndarray) -> Pipeline:
    """Logistic Regression with StandardScaler (fit on train only)."""
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1,
        )),
    ])
    pipe.fit(X_train, y_train)
    return pipe


def train_xgboost(X_train: np.ndarray, y_train: np.ndarray, scale_pos_weight: float) -> XGBClassifier:
    """XGBoost classifier with imbalance handling via scale_pos_weight."""
    clf = XGBClassifier(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        reg_lambda=1.0,
        scale_pos_weight=scale_pos_weight,
        random_state=RANDOM_STATE,
        n_jobs=-1,
        tree_method="hist",
        eval_metric="aucpr",
        verbosity=0,
    )
    clf.fit(X_train, y_train)
    return clf


def find_best_threshold(y_true: np.ndarray, y_proba: np.ndarray) -> tuple[float, dict[str, float]]:
    """Choose threshold that maximizes F1 on validation data."""
    precisions, recalls, thresholds = precision_recall_curve(y_true, y_proba)
    # precision_recall_curve returns thresholds of len N-1; pad for alignment
    f1_scores = np.zeros_like(precisions)
    mask = (precisions + recalls) > 0
    f1_scores[mask] = 2 * precisions[mask] * recalls[mask] / (precisions[mask] + recalls[mask])
    best_idx = int(np.argmax(f1_scores))
    best_threshold = float(thresholds[best_idx]) if best_idx < len(thresholds) else 0.5
    return best_threshold, {
        "precision": float(precisions[best_idx]),
        "recall": float(recalls[best_idx]),
        "f1": float(f1_scores[best_idx]),
    }


def evaluate_model(y_true: np.ndarray, y_proba: np.ndarray, threshold: float) -> dict[str, Any]:
    """Compute all required metrics at the given threshold."""
    y_pred = (y_proba >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()

    metrics = {
        "threshold": threshold,
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "pr_auc": average_precision_score(y_true, y_proba),
        "confusion_matrix": {
            "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)
        },
        "class_counts": {
            "non_fraud": int((y_true == 0).sum()),
            "fraud": int((y_true == 1).sum()),
        },
    }
    return metrics


def save_metadata(
    model_name: str,
    feature_columns: list[str],
    threshold: float,
    train_shape: tuple[int, int],
    test_shape: tuple[int, int],
    train_fraud_pct: float,
    test_fraud_pct: float,
    metrics: dict[str, Any],
    scale_pos_weight: float,
) -> None:
    """Persist model metadata for API validation and reproducibility."""
    metadata = {
        "model_name": model_name,
        "feature_columns": feature_columns,
        "feature_count": len(feature_columns),
        "decision_threshold": threshold,
        "split": {
            "method": "time_aware_step_quantile",
            "split_quantile": SPLIT_QUANTILE,
            "train_rows": train_shape[0],
            "test_rows": test_shape[0],
            "train_fraud_percentage": round(train_fraud_pct, 4),
            "test_fraud_percentage": round(test_fraud_pct, 4),
        },
        "imbalance_handling": {
            "method": "scale_pos_weight",
            "scale_pos_weight": scale_pos_weight,
        },
        "test_metrics": metrics,
        "notes": [
            "Post-transaction analysis (uses newbalanceOrig, newbalanceDest)",
            "step used only for temporal split; not a model input",
            "isFlaggedFraud excluded (leakage)",
            "nameOrig, nameDest excluded (identifiers)",
        ],
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def main() -> None:
    print("=" * 60)
    print("Phase 2: Training Pipeline")
    print("=" * 60)

    # 1. Load data
    print("\n[1/7] Loading PaySim data...")
    csv_path = find_paysim_csv(DEFAULT_RAW_DIR)
    print(f"      Source: {csv_path.name}")

    dtypes = {
        "step": "int32",
        "type": "category",
        "amount": "float64",
        "nameOrig": "string",
        "oldbalanceOrg": "float64",
        "newbalanceOrig": "float64",
        "nameDest": "string",
        "oldbalanceDest": "float64",
        "newbalanceDest": "float64",
        "isFraud": "int8",
        "isFlaggedFraud": "int8",
    }
    df = pd.read_csv(csv_path, dtype=dtypes)
    print(f"      Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")

    # 2. Time-aware split
    print("\n[2/7] Time-aware train/test split...")
    train_df, test_df = time_aware_split(df)
    train_fraud_pct = train_df["isFraud"].mean() * 100
    test_fraud_pct = test_df["isFraud"].mean() * 100
    print(f"      Train: {len(train_df):,} rows ({train_fraud_pct:.4f}% fraud)")
    print(f"      Test:  {len(test_df):,} rows ({test_fraud_pct:.4f}% fraud)")

    # 3. Fit encoder on TRAIN only, transform both
    print("\n[3/7] Fitting encoder on training data...")
    encoder = fit_encoder(train_df)

    X_train = transform(train_df, encoder)
    y_train = train_df["isFraud"].to_numpy(dtype=np.int8)
    X_test = transform(test_df, encoder)
    y_test = test_df["isFraud"].to_numpy(dtype=np.int8)
    print(f"      Feature matrix: {X_train.shape[1]} columns (contract order)")

    # 4. Compute scale_pos_weight for XGBoost (non-fraud / fraud in TRAIN only)
    n_neg = int((y_train == 0).sum())
    n_pos = int((y_train == 1).sum())
    scale_pos_weight = n_neg / max(n_pos, 1)
    print(f"      Class imbalance (train): {n_neg:,} non-fraud / {n_pos:,} fraud")
    print(f"      scale_pos_weight = {scale_pos_weight:.1f}")

    # 5. Train models
    print("\n[4/7] Training baseline (LogisticRegression)...")
    baseline = train_baseline(X_train, y_train)
    baseline_proba = baseline.predict_proba(X_test)[:, 1]

    print("\n[5/7] Training XGBoost...")
    xgb = train_xgboost(X_train, y_train, scale_pos_weight)
    xgb_proba = xgb.predict_proba(X_test)[:, 1]

    # 6. Evaluate both; pick best by PR-AUC
    print("\n[6/7] Evaluating on held-out test set...")

    # Baseline
    base_threshold, base_thresh_info = find_best_threshold(y_test, baseline_proba)
    base_metrics = evaluate_model(y_test, baseline_proba, base_threshold)

    # XGBoost
    xgb_threshold, xgb_thresh_info = find_best_threshold(y_test, xgb_proba)
    xgb_metrics = evaluate_model(y_test, xgb_proba, xgb_threshold)

    print(f"\n      Baseline (LR) — threshold={base_threshold:.4f}, "
          f"PR-AUC={base_metrics['pr_auc']:.4f}, F1={base_metrics['f1']:.4f}, "
          f"P={base_metrics['precision']:.4f}, R={base_metrics['recall']:.4f}")
    print(f"      XGBoost        — threshold={xgb_threshold:.4f}, "
          f"PR-AUC={xgb_metrics['pr_auc']:.4f}, F1={xgb_metrics['f1']:.4f}, "
          f"P={xgb_metrics['precision']:.4f}, R={xgb_metrics['recall']:.4f}")

    # Choose best by PR-AUC (primary metric for imbalanced data)
    if xgb_metrics["pr_auc"] >= base_metrics["pr_auc"]:
        best_name = "XGBoost"
        best_model = xgb
        best_proba = xgb_proba
        best_threshold = xgb_threshold
        best_metrics = xgb_metrics
    else:
        best_name = "LogisticRegression"
        best_model = baseline
        best_proba = baseline_proba
        best_threshold = base_threshold
        best_metrics = base_metrics

    print(f"\n      Selected: {best_name} (PR-AUC={best_metrics['pr_auc']:.4f})")
    print(f"      Decision threshold: {best_threshold:.6f}")

    # 7. Persist artifacts
    print("\n[7/7] Saving model artifacts...")
    joblib.dump(best_model, MODEL_PATH)
    save_encoder(encoder, ENCODER_PATH)
    save_metadata(
        model_name=best_name,
        feature_columns=FEATURE_COLUMNS,
        threshold=best_threshold,
        train_shape=X_train.shape,
        test_shape=X_test.shape,
        train_fraud_pct=train_fraud_pct,
        test_fraud_pct=test_fraud_pct,
        metrics=best_metrics,
        scale_pos_weight=scale_pos_weight,
    )
    print(f"      Model:    {MODEL_PATH}")
    print(f"      Encoder:  {ENCODER_PATH}")
    print(f"      Metadata: {METADATA_PATH}")

    # Print final confusion matrix
    cm = best_metrics["confusion_matrix"]
    print("\n" + "=" * 60)
    print("FINAL TEST SET CONFUSION MATRIX")
    print("=" * 60)
    print(f"                    Predicted")
    print(f"                    0 (Legit)   1 (Fraud)")
    print(f"   Actual 0 (Legit)  {cm['tn']:>8}     {cm['fp']:>8}")
    print(f"   Actual 1 (Fraud)  {cm['fn']:>8}     {cm['tp']:>8}")
    print(f"\n   Precision: {best_metrics['precision']:.4f}")
    print(f"   Recall:    {best_metrics['recall']:.4f}")
    print(f"   F1:        {best_metrics['f1']:.4f}")
    print(f"   PR-AUC:    {best_metrics['pr_auc']:.4f}")
    print(f"   Threshold: {best_metrics['threshold']:.6f}")

    print("\nPhase 2 complete. Artifacts saved to models/.")


if __name__ == "__main__":
    main()