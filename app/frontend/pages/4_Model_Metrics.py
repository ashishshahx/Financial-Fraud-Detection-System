"""Streamlit page — Model Metrics (held-out test set evaluation)."""

import json
from pathlib import Path

import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="Model Metrics", page_icon="📈", layout="wide")

# Metrics come from training metadata (models/metadata.json), resolved relative to repo root.
METADATA_PATH = Path(__file__).resolve().parents[2] / "models" / "metadata.json"


def load_metadata() -> dict:
    with open(METADATA_PATH, encoding="utf-8") as f:
        return json.load(f)


try:
    meta = load_metadata()
except FileNotFoundError:
    st.title("📈 Model Metrics")
    st.error(f"❌ metadata.json not found at `{METADATA_PATH}`. Train the model first (see README).")
    st.stop()

m = meta["test_metrics"]

# Page title
st.title("📈 Model Metrics")
st.caption(f"Evaluation on held-out test set ({meta['model_name']}, threshold {m['threshold']:.4f} tuned on validation set).")

# Core metrics
st.subheader("🎯 Core Metrics")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Precision", f"{m['precision']:.4f}", help="Of predicted fraud, how much was truly fraud")
with col2:
    st.metric("Recall", f"{m['recall']:.4f}", help="Of true fraud, how much was detected")
with col3:
    st.metric("F1 Score", f"{m['f1']:.4f}")
with col4:
    st.metric("PR-AUC", f"{m['pr_auc']:.4f}", help="Area under Precision-Recall curve (better than ROC-AUC for imbalanced data)")

# Confusion matrix
st.subheader("🔀 Confusion Matrix")
cm = m["confusion_matrix"]

fig = go.Figure(go.Heatmap(
    z=[[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]],
    x=["Predicted NOT_FRAUD", "Predicted FRAUD"],
    y=["Actual NOT_FRAUD", "Actual FRAUD"],
    text=[[f"{cm['tn']:,}", f"{cm['fp']:,}"], [f"{cm['fn']:,}", f"{cm['tp']:,}"]],
    texttemplate="%{text}",
    textfont={"size": 16},
    colorscale=[[0, "#dcfce7"], [0.5, "#fef3c7"], [1, "#ef4444"]],
    showscale=False,
    xgap=3,
    ygap=3,
))
fig.update_layout(
    title="Held-Out Test Set Confusion Matrix",
    height=350,
    template="plotly_white",
    yaxis=dict(autorange="reversed"),
)
st.plotly_chart(fig, use_container_width=True)

col_tn, col_fp, col_fn, col_tp = st.columns(4)
with col_tn:
    st.metric("True Negatives", f"{cm['tn']:,}")
with col_fp:
    st.metric("False Positives", f"{cm['fp']:,}", help="Legitimate transactions flagged as fraud")
with col_fn:
    st.metric("False Negatives", f"{cm['fn']:,}", help="Fraud missed by the model")
with col_tp:
    st.metric("True Positives", f"{cm['tp']:,}")

# Test set composition
st.subheader("📊 Test Set Composition")
cc = m["class_counts"]
total = cc["fraud"] + cc["non_fraud"]
col1, col2 = st.columns(2)
with col1:
    st.metric("Total Test Rows", f"{total:,}")
with col2:
    st.metric("Fraud Rate", f"{cc['fraud'] / total * 100:.4f}%")

# Training configuration
with st.expander("⚙️ Training & Split Configuration"):
    sp = meta["split"]
    ih = meta["imbalance_handling"]
    st.markdown(
        f"""
**Split:** {sp['method']} (quantile {sp['split_quantile']}) — train {sp['train_rows']:,} rows, test {sp['test_rows']:,} rows

**Train fraud rate:** {sp['train_fraud_percentage']:.4f}% | **Test fraud rate:** {sp['test_fraud_percentage']:.4f}%

**Imbalance handling:** {ih['method']} = {ih['scale_pos_weight']:.1f}

**Decision threshold:** {meta['decision_threshold']:.16f} (tuned on validation set)

**Feature columns ({meta['feature_count']}):** {', '.join(meta['feature_columns'])}

**Notes:**
"""
    )
    for note in meta.get("notes", []):
        st.markdown(f"- {note}")
