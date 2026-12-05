"""Held-out evaluation for the trained PaySim fraud model.

Reloads saved artifacts (models/model.joblib, models/preprocessor.joblib,
models/metadata.json), rebuilds the SAME time-aware split as training,
and computes the full metric suite on the held-out test set only.

Writes: docs/evaluation_report.json + prints a human-readable report.

Run AFTER training/train.py:
    python -I training/evaluate.py
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.ml.preprocessing import get_feature_names, transform
from training.eda import find_paysim_csv
from training.train import SPLIT_QUANTILE, time_aware_split

MODELS_DIR = PROJECT_ROOT / "models"
REPORT_PATH = PROJECT_ROOT / "docs" / "evaluation_report.json"


def load_artifacts() -> tuple[object, object, dict]:
    """Load model, encoder, and metadata saved by train.py."""
    model = joblib.load(MODELS_DIR / "model.joblib")
    encoder = joblib.load(MODELS_DIR / "preprocessor.joblib")
    metadata = json.loads((MODELS_DIR / "metadata.json").read_text(encoding="utf-8"))
    return model, encoder, metadata


def main() -> None:
    print("=" * 60)
    print("Phase 2: Held-Out Evaluation")
    print("=" * 60)

    model, encoder, metadata = load_artifacts()
    print(f"\nModel: {metadata['model_name']}")
    print(f"Training threshold: {metadata['decision_threshold']:.6f}")

    # Rebuild the identical split — must match train.py exactly
    csv_path = find_paysim_csv(PROJECT_ROOT / "data" / "raw")
    df = pd.read_csv(
        csv_path,
        dtype={
            "step": "int32", "type": "category", "amount": "float64",
            "oldbalanceOrg": "float64", "newbalanceOrig": "float64",
            "oldbalanceDest": "float64", "newbalanceDest": "float64",
            "isFraud": "int8",
        },
    )
    _, test_df = time_aware_split(df, SPLIT_QUANTILE)

    X_test = transform(test_df, encoder)
    y_test = test_df["isFraud"].to_numpy(dtype=np.int8)
    print(f"Test set: {len(y_test):,} rows, {int(y_test.sum()):,} fraud "
          f"({y_test.mean() * 100:.4f}%)")

    # Verify feature count matches metadata (contract drift guard)
    if X_test.shape[1] != metadata["feature_count"]:
        raise RuntimeError(
            f"Feature count mismatch: model expects {metadata['feature_count']}, "
            f"pipeline produced {X_test.shape[1]}"
        )

    y_proba = model.predict_proba(X_test)[:, 1]
    threshold = float(metadata["decision_threshold"])
    y_pred = (y_proba >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    prec, rec, _ = precision_recall_curve(y_test, y_proba)

    report = {
        "date": date.today().isoformat(),
        "model_name": metadata["model_name"],
        "threshold": threshold,
        "features": get_feature_names(),
        "test_rows": int(len(y_test)),
        "test_fraud_count": int(y_test.sum()),
        "test_fraud_pct": round(float(y_test.mean() * 100), 4),
        "metrics": {
            "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
            "f1": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
            "pr_auc": round(float(average_precision_score(y_test, y_proba)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
        },
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "at_best_f1_threshold": None,  # filled below
    }

    # Also report metrics at the best-F1 threshold for comparison
    f1s = np.zeros_like(prec)
    m = (prec + rec) > 0
    f1s[m] = 2 * prec[m] * rec[m] / (prec[m] + rec[m])
    best_i = int(np.argmax(f1s))
    best_thr = float(precision_recall_curve(y_test, y_proba)[2][best_i])
    y_best = (y_proba >= best_thr).astype(int)
    report["at_best_f1_threshold"] = {
        "threshold": round(best_thr, 6),
        "precision": round(float(precision_score(y_test, y_best, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_best, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, y_best, zero_division=0)), 4),
    }

    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")

    cm = report["confusion_matrix"]
    print("\n" + "=" * 60)
    print(f"HELD-OUT TEST REPORT — {metadata['model_name']}")
    print("=" * 60)
    print(f"                    Predicted")
    print(f"                    0 (Legit)   1 (Fraud)")
    print(f"   Actual 0 (Legit)  {cm['tn']:>8}     {cm['fp']:>8}")
    print(f"   Actual 1 (Fraud)  {cm['fn']:>8}     {cm['tp']:>8}")
    for k, v in report["metrics"].items():
        print(f"   {k:<10}: {v:.4f}")
    print(f"\n   At best-F1 threshold ({best_thr:.4f}): "
          f"P={report['at_best_f1_threshold']['precision']:.4f} "
          f"R={report['at_best_f1_threshold']['recall']:.4f} "
          f"F1={report['at_best_f1_threshold']['f1']:.4f}")
    print(f"\nReport saved: {REPORT_PATH}")
    print("\nEvaluation complete.")


if __name__ == "__main__":
    main()
