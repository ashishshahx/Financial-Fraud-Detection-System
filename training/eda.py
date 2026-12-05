"""Reproducible Exploratory Data Analysis (EDA) for the PaySim dataset.

Generates summary statistics (JSON) and focused PNG charts in ``docs/assets/eda/``
using only dependencies already present in the ``fraud-detection`` environment.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DEFAULT_CHART_DIR = PROJECT_ROOT / "docs" / "assets" / "eda"
DEFAULT_SUMMARY_PATH = PROJECT_ROOT / "docs" / "assets" / "eda" / "eda_summary.json"


def find_paysim_csv(raw_dir: Path) -> Path:
    """Locate the PaySim CSV file inside ``raw_dir``."""
    csv_files = sorted(raw_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in {raw_dir}. Download PaySim into data/raw/ first."
        )
    if len(csv_files) == 1:
        return csv_files[0]
    for path in csv_files:
        if "log" in path.name.lower() or "paysim" in path.name.lower():
            return path
    return csv_files[0]


def _load_font(size: int) -> ImageFont.ImageFont:
    """Load a readable TrueType font on Windows with default bitmap fallback."""
    candidates = [
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/consola.ttf"),
    ]
    for font_path in candidates:
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def _new_canvas(width: int = 1200, height: int = 620) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (width, height), "#FFFFFF")
    return img, ImageDraw.Draw(img)


def _draw_bar_panel(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    labels: list[str],
    values: list[float],
    colors: list[str],
    value_labels: list[str],
    y_label: str = "",
) -> None:
    """Draw a clean vertical bar chart inside ``box = (x0, y0, x1, y1)``."""
    x0, y0, x1, y1 = box
    font_title = _load_font(20)
    font_axis = _load_font(14)
    font_val = _load_font(13)

    draw.text((x0, y0), title, fill="#111827", font=font_title)
    if y_label:
        draw.text((x0, y0 + 26), y_label, fill="#4B5563", font=font_axis)

    px0, py0, px1, py1 = x0 + 65, y0 + 55, x1 - 20, y1 - 55
    draw.rectangle((px0, py0, px1, py1), outline="#D1D5DB", width=1)

    max_val = max(values) if values and max(values) > 0 else 1.0
    for frac in (0.25, 0.5, 0.75, 1.0):
        gy = int(py1 - frac * (py1 - py0))
        draw.line((px0, gy, px1, gy), fill="#F3F4F6", width=1)
        tick_text = f"{max_val * frac:,.1f}" if max_val < 100 else f"{max_val * frac:,.0f}"
        draw.text((x0 + 4, gy - 8), tick_text, fill="#6B7280", font=font_axis)
    draw.text((x0 + 4, py1 - 8), "0", fill="#6B7280", font=font_axis)

    n = max(len(labels), 1)
    slot_w = (px1 - px0) / n
    bar_w = max(int(slot_w * 0.55), 16)
    for idx, (label, val, color, v_txt) in enumerate(zip(labels, values, colors, value_labels)):
        cx = px0 + (idx + 0.5) * slot_w
        bx0 = int(cx - bar_w / 2)
        bx1 = int(cx + bar_w / 2)
        bh = int((val / max_val) * (py1 - py0 - 15))
        by0 = py1 - bh
        draw.rectangle((bx0, by0, bx1, py1), fill=color)
        draw.text((bx0, max(py0 + 2, by0 - 20)), v_txt, fill="#111827", font=font_val)
        draw.text((bx0, py1 + 8), label, fill="#374151", font=font_axis)


def _draw_line_panel(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    x_vals: list[int],
    y_vals: list[float],
    color: str,
    x_label: str,
    y_label: str,
) -> None:
    """Draw a clean line chart inside ``box``."""
    x0, y0, x1, y1 = box
    font_title = _load_font(20)
    font_axis = _load_font(14)

    draw.text((x0, y0), title, fill="#111827", font=font_title)
    draw.text((x0, y0 + 26), y_label, fill="#4B5563", font=font_axis)

    px0, py0, px1, py1 = x0 + 70, y0 + 55, x1 - 20, y1 - 55
    draw.rectangle((px0, py0, px1, py1), outline="#D1D5DB", width=1)

    max_y = max(y_vals) if y_vals and max(y_vals) > 0 else 1.0
    for frac in (0.25, 0.5, 0.75, 1.0):
        gy = int(py1 - frac * (py1 - py0))
        draw.line((px0, gy, px1, gy), fill="#F3F4F6", width=1)
        tick = f"{max_y * frac:.2f}" if max_y < 10 else f"{max_y * frac:,.0f}"
        draw.text((x0 + 4, gy - 8), tick, fill="#6B7280", font=font_axis)
    draw.text((x0 + 4, py1 - 8), "0", fill="#6B7280", font=font_axis)

    if len(x_vals) > 1:
        min_x, max_x = min(x_vals), max(x_vals)
        span_x = max(max_x - min_x, 1)
        pts = [
            (
                int(px0 + ((xv - min_x) / span_x) * (px1 - px0)),
                int(py1 - (yv / max_y) * (py1 - py0 - 10)),
            )
            for xv, yv in zip(x_vals, y_vals)
        ]
        draw.line(pts, fill=color, width=3)
        for tick_x in (min_x, (min_x + max_x) // 2, max_x):
            tx = int(px0 + ((tick_x - min_x) / span_x) * (px1 - px0))
            draw.text((tx - 10, py1 + 8), str(tick_x), fill="#374151", font=font_axis)
    draw.text(((px0 + px1) // 2 - 40, py1 + 30), x_label, fill="#4B5563", font=font_axis)


def compute_eda_summary(df: pd.DataFrame, csv_path: Path) -> dict[str, Any]:
    """Compute comprehensive, factual EDA statistics from the PaySim dataframe."""
    n_rows, n_cols = df.shape
    fraud_counts = df["isFraud"].value_counts().sort_index()
    flagged_counts = df["isFlaggedFraud"].value_counts().sort_index()

    type_rows: list[dict[str, Any]] = []
    for tx_type, grp in df.groupby("type", sort=False):
        n_type = int(len(grp))
        n_fraud = int(grp["isFraud"].sum())
        n_flagged = int(grp["isFlaggedFraud"].sum())
        type_rows.append(
            {
                "type": str(tx_type),
                "count": n_type,
                "pct_of_total": round(n_type / n_rows * 100, 4),
                "fraud_count": n_fraud,
                "fraud_rate_pct": round(n_fraud / n_type * 100, 4) if n_type else 0.0,
                "flagged_count": n_flagged,
                "amount_median": round(float(grp["amount"].median()), 2),
                "amount_mean": round(float(grp["amount"].mean()), 2),
                "amount_max": round(float(grp["amount"].max()), 2),
            }
        )
    type_rows.sort(key=lambda r: r["count"], reverse=True)

    # Amount quantiles by class
    amount_stats: dict[str, dict[str, float]] = {}
    for label, sub in [("overall", df), ("non_fraud", df[df["isFraud"] == 0]), ("fraud", df[df["isFraud"] == 1])]:
        s = sub["amount"]
        amount_stats[label] = {
            "count": int(len(s)),
            "min": round(float(s.min()), 2),
            "p25": round(float(s.quantile(0.25)), 2),
            "median": round(float(s.median()), 2),
            "mean": round(float(s.mean()), 2),
            "p75": round(float(s.quantile(0.75)), 2),
            "p95": round(float(s.quantile(0.95)), 2),
            "p99": round(float(s.quantile(0.99)), 2),
            "max": round(float(s.max()), 2),
            "zero_count": int((s == 0).sum()),
        }

    # Balance & leakage diagnostics (especially on TRANSFER + CASH_OUT where fraud occurs)
    orig_err = (df["newbalanceOrig"] + df["amount"] - df["oldbalanceOrg"]).abs()
    dest_err = (df["oldbalanceDest"] + df["amount"] - df["newbalanceDest"]).abs()

    is_merchant_dest = df["nameDest"].str.startswith("M")
    is_merchant_orig = df["nameOrig"].str.startswith("M")

    tc_mask = df["type"].isin(["TRANSFER", "CASH_OUT"])
    balance_diagnostics: dict[str, Any] = {
        "merchant_orig_count": int(is_merchant_orig.sum()),
        "merchant_dest_count": int(is_merchant_dest.sum()),
        "merchant_dest_fraud_count": int(df.loc[is_merchant_dest, "isFraud"].sum()),
        "merchant_dest_all_zero_dest_balances": bool(
            (df.loc[is_merchant_dest, ["oldbalanceDest", "newbalanceDest"]] == 0).all().all()
        ),
        "overall_orig_exact_match_pct": round(float((orig_err < 0.01).mean() * 100), 4),
        "overall_dest_exact_match_pct": round(float((dest_err < 0.01).mean() * 100), 4),
    }

    for cls_val, cls_name in [(0, "non_fraud_transfer_cashout"), (1, "fraud_transfer_cashout")]:
        sub_mask = tc_mask & (df["isFraud"] == cls_val)
        sub = df.loc[sub_mask]
        sub_orig_err = orig_err.loc[sub_mask]
        sub_dest_err = dest_err.loc[sub_mask]
        n_sub = len(sub)
        balance_diagnostics[cls_name] = {
            "count": int(n_sub),
            "oldbalanceOrg_eq_0_pct": round(float((sub["oldbalanceOrg"] == 0).mean() * 100), 2),
            "newbalanceOrig_eq_0_pct": round(float((sub["newbalanceOrig"] == 0).mean() * 100), 2),
            "oldbalanceOrg_eq_amount_pct": round(
                float(((sub["oldbalanceOrg"] - sub["amount"]).abs() < 0.01).mean() * 100), 2
            ),
            "orig_balance_consistent_pct": round(float((sub_orig_err < 0.01).mean() * 100), 2),
            "dest_balance_unchanged_nonzero_amt_pct": round(
                float(((sub["oldbalanceDest"] == sub["newbalanceDest"]) & (sub["amount"] > 0)).mean() * 100), 2
            ),
            "dest_balance_consistent_pct": round(float((sub_dest_err < 0.01).mean() * 100), 2),
        }

    # isFlaggedFraud diagnostics
    gt_200k_transfer = df[(df["type"] == "TRANSFER") & (df["amount"] > 200000)]
    flagged_df = df[df["isFlaggedFraud"] == 1]
    flagged_diagnostics = {
        "total_flagged": int(len(flagged_df)),
        "flagged_and_fraud": int((flagged_df["isFraud"] == 1).sum()),
        "flagged_types": {str(k): int(v) for k, v in flagged_df["type"].value_counts().items()},
        "flagged_min_amount": round(float(flagged_df["amount"].min()), 2) if len(flagged_df) else 0.0,
        "transfer_gt_200k_count": int(len(gt_200k_transfer)),
        "transfer_gt_200k_fraud_count": int(gt_200k_transfer["isFraud"].sum()),
    }

    # Temporal step diagnostics
    step_grouped = df.groupby("step").agg(tx_count=("isFraud", "size"), fraud_count=("isFraud", "sum"))
    step_grouped["fraud_rate_pct"] = step_grouped["fraud_count"] / step_grouped["tx_count"] * 100
    df_day = ((df["step"] - 1) // 24) + 1
    day_grouped = df.groupby(df_day).agg(tx_count=("isFraud", "size"), fraud_count=("isFraud", "sum"))
    day_grouped["fraud_rate_pct"] = day_grouped["fraud_count"] / day_grouped["tx_count"] * 100

    # Train/test temporal split simulation (first 80% steps vs last 20% steps)
    split_step = int(df["step"].quantile(0.8))
    train_mask = df["step"] <= split_step
    test_mask = df["step"] > split_step

    # Identifier cardinality & overlap across temporal split
    orig_train = set(df.loc[train_mask, "nameOrig"].unique())
    orig_test = set(df.loc[test_mask, "nameOrig"].unique())
    dest_train = set(df.loc[train_mask, "nameDest"].unique())
    dest_test = set(df.loc[test_mask, "nameDest"].unique())

    identifier_stats = {
        "nameOrig_unique": int(df["nameOrig"].nunique()),
        "nameDest_unique": int(df["nameDest"].nunique()),
        "nameOrig_max_freq": int(df["nameOrig"].value_counts().iloc[0]),
        "nameDest_max_freq": int(df["nameDest"].value_counts().iloc[0]),
        "temporal_80_20_split_step": split_step,
        "train_rows": int(train_mask.sum()),
        "train_fraud_count": int(df.loc[train_mask, "isFraud"].sum()),
        "train_fraud_rate_pct": round(float(df.loc[train_mask, "isFraud"].mean() * 100), 4),
        "test_rows": int(test_mask.sum()),
        "test_fraud_count": int(df.loc[test_mask, "isFraud"].sum()),
        "test_fraud_rate_pct": round(float(df.loc[test_mask, "isFraud"].mean() * 100), 4),
        "nameOrig_overlap_test_pct": round(len(orig_train & orig_test) / max(len(orig_test), 1) * 100, 4),
        "nameDest_overlap_test_pct": round(len(dest_train & dest_test) / max(len(dest_test), 1) * 100, 4),
    }

    return {
        "file_name": csv_path.name,
        "file_size_bytes": int(csv_path.stat().st_size),
        "shape": {"rows": int(n_rows), "columns": int(n_cols)},
        "columns": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "missing_values": {col: int(cnt) for col, cnt in df.isna().sum().items()},
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "class_distribution": {
            "non_fraud_count": int(fraud_counts.get(0, 0)),
            "fraud_count": int(fraud_counts.get(1, 0)),
            "fraud_percentage": round(float(fraud_counts.get(1, 0) / n_rows * 100), 4),
            "imbalance_ratio_nonfraud_per_fraud": round(
                float(fraud_counts.get(0, 0) / max(fraud_counts.get(1, 1), 1)), 2
            ),
            "flagged_fraud_count": int(flagged_counts.get(1, 0)),
        },
        "transaction_types": type_rows,
        "amount_stats": amount_stats,
        "balance_diagnostics": balance_diagnostics,
        "flagged_diagnostics": flagged_diagnostics,
        "step_summary": {
            "min_step": int(df["step"].min()),
            "max_step": int(df["step"].max()),
            "unique_steps": int(df["step"].nunique()),
            "steps_with_zero_tx": int(df["step"].max() - df["step"].nunique()),
            "mean_fraud_per_step": round(float(step_grouped["fraud_count"].mean()), 2),
            "max_tx_in_single_step": int(step_grouped["tx_count"].max()),
            "min_tx_in_single_step": int(step_grouped["tx_count"].min()),
            "daily_series": [
                {
                    "day": int(day),
                    "tx_count": int(row["tx_count"]),
                    "fraud_count": int(row["fraud_count"]),
                    "fraud_rate_pct": round(float(row["fraud_rate_pct"]), 4),
                }
                for day, row in day_grouped.iterrows()
            ],
        },
        "identifier_and_split_stats": identifier_stats,
    }


def generate_charts(summary: dict[str, Any], df: pd.DataFrame, chart_dir: Path) -> list[Path]:
    """Create 4 concise PNG visualizations for the EDA report."""
    chart_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []

    # 1. Transaction type distribution & fraud counts by type
    types = summary["transaction_types"]
    img1, draw1 = _new_canvas(1240, 560)
    _draw_bar_panel(
        draw1,
        (25, 20, 605, 535),
        "Transaction Volume by Type",
        [t["type"] for t in types],
        [float(t["count"]) for t in types],
        ["#2563EB", "#3B82F6", "#60A5FA", "#93C5FD", "#BFDBFE"],
        [f"{t['count']:,} ({t['pct_of_total']:.1f}%)" for t in types],
        "Number of transactions",
    )
    _draw_bar_panel(
        draw1,
        (635, 20, 1215, 535),
        "Fraud Count & Rate by Transaction Type",
        [t["type"] for t in types],
        [float(t["fraud_count"]) for t in types],
        ["#9CA3AF" if t["fraud_count"] == 0 else "#DC2626" for t in types],
        [f"{t['fraud_count']:,} ({t['fraud_rate_pct']:.3f}%)" for t in types],
        "Fraudulent transactions (isFraud=1)",
    )
    p1 = chart_dir / "01_type_and_fraud_distribution.png"
    img1.save(p1)
    generated.append(p1)

    # 2. Amount quantile comparison (Non-Fraud vs Fraud)
    amt = summary["amount_stats"]
    img2, draw2 = _new_canvas(1240, 560)
    _draw_bar_panel(
        draw2,
        (25, 20, 605, 535),
        "Non-Fraud Amount Quantiles (isFraud=0)",
        ["P25", "Median", "Mean", "P75", "P95"],
        [amt["non_fraud"]["p25"], amt["non_fraud"]["median"], amt["non_fraud"]["mean"], amt["non_fraud"]["p75"], amt["non_fraud"]["p95"]],
        ["#2563EB"] * 5,
        [f"{v:,.0f}" for v in [amt["non_fraud"]["p25"], amt["non_fraud"]["median"], amt["non_fraud"]["mean"], amt["non_fraud"]["p75"], amt["non_fraud"]["p95"]]],
        "Amount (simulation currency)",
    )
    _draw_bar_panel(
        draw2,
        (635, 20, 1215, 535),
        "Fraud Amount Quantiles (isFraud=1)",
        ["P25", "Median", "Mean", "P75", "P95"],
        [amt["fraud"]["p25"], amt["fraud"]["median"], amt["fraud"]["mean"], amt["fraud"]["p75"], amt["fraud"]["p95"]],
        ["#DC2626"] * 5,
        [f"{v:,.0f}" for v in [amt["fraud"]["p25"], amt["fraud"]["median"], amt["fraud"]["mean"], amt["fraud"]["p75"], amt["fraud"]["p95"]]],
        "Amount (simulation currency)",
    )
    p2 = chart_dir / "02_amount_quantiles_by_class.png"
    img2.save(p2)
    generated.append(p2)

    # 3. Temporal pattern across simulation days (derived from step)
    daily = summary["step_summary"]["daily_series"]
    days = [d["day"] for d in daily]
    img3, draw3 = _new_canvas(1240, 560)
    _draw_line_panel(
        draw3,
        (25, 20, 605, 535),
        "Daily Transaction Volume Across 31 Simulation Days",
        days,
        [float(d["tx_count"]) for d in daily],
        "#2563EB",
        "Simulation Day ((step-1)//24 + 1)",
        "Transactions per day",
    )
    _draw_line_panel(
        draw3,
        (635, 20, 1215, 535),
        "Daily Fraud Rate (%) Across Simulation Days",
        days,
        [float(d["fraud_rate_pct"]) for d in daily],
        "#DC2626",
        "Simulation Day ((step-1)//24 + 1)",
        "Fraud rate (%)",
    )
    p3 = chart_dir / "03_temporal_step_patterns.png"
    img3.save(p3)
    generated.append(p3)

    # 4. Balance consistency & simulator cancellation pattern (TRANSFER + CASH_OUT)
    bd = summary["balance_diagnostics"]
    nf = bd["non_fraud_transfer_cashout"]
    fr = bd["fraud_transfer_cashout"]
    img4, draw4 = _new_canvas(1240, 560)
    metrics_labels = ["newOrig==0", "oldOrg==amt", "origMatch", "destUnchg"]
    nf_vals = [nf["newbalanceOrig_eq_0_pct"], nf["oldbalanceOrg_eq_amount_pct"], nf["orig_balance_consistent_pct"], nf["dest_balance_unchanged_nonzero_amt_pct"]]
    fr_vals = [fr["newbalanceOrig_eq_0_pct"], fr["oldbalanceOrg_eq_amount_pct"], fr["orig_balance_consistent_pct"], fr["dest_balance_unchanged_nonzero_amt_pct"]]
    _draw_bar_panel(
        draw4,
        (25, 20, 605, 535),
        "Non-Fraud TRANSFER/CASH_OUT Balance Patterns (%)",
        metrics_labels,
        nf_vals,
        ["#2563EB"] * 4,
        [f"{v:.1f}%" for v in nf_vals],
        "Percentage of non-fraud TRANSFER/CASH_OUT",
    )
    _draw_bar_panel(
        draw4,
        (635, 20, 1215, 535),
        "Fraud TRANSFER/CASH_OUT Balance Patterns (%)",
        metrics_labels,
        fr_vals,
        ["#DC2626"] * 4,
        [f"{v:.1f}%" for v in fr_vals],
        "Percentage of fraud TRANSFER/CASH_OUT",
    )
    p4 = chart_dir / "04_balance_patterns_leakage.png"
    img4.save(p4)
    generated.append(p4)

    return generated


def run_eda(raw_dir: Path, chart_dir: Path, summary_path: Path) -> dict[str, Any]:
    """Load PaySim CSV, compute statistics, write JSON summary, and render charts."""
    csv_path = find_paysim_csv(raw_dir)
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
    summary = compute_eda_summary(df, csv_path)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    charts = generate_charts(summary, df, chart_dir)
    summary["charts"] = [str(p.relative_to(PROJECT_ROOT)).replace("\\", "/") for p in charts]
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run reproducible EDA on PaySim raw CSV.")
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR)
    parser.add_argument("--chart-dir", type=Path, default=DEFAULT_CHART_DIR)
    parser.add_argument("--summary-path", type=Path, default=DEFAULT_SUMMARY_PATH)
    args = parser.parse_args()

    summary = run_eda(args.raw_dir, args.chart_dir, args.summary_path)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
