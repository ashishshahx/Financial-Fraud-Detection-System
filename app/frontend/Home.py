"""Streamlit Home page — AI-Based Financial Fraud Detection System."""

import os

import streamlit as st
from streamlit.navigation.page import StreamlitPage

# Configure page
st.set_page_config(
    page_title="AI Fraud Detection",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject minimal CSS for visual polish (design pending)
st.markdown(
    """
<style>
/* Consistent color variables (placeholder — swap for brand colors) */
:root {
  --primary: #1f77b4;
  --success: #2ca02c;
  --warning: #ff7f0e;
  --danger: #d62728;
  --bg: #ffffff;
  --text: #1a1a1a;
  --muted: #6b7280;
  --border: #e5e7eb;
  --card-bg: #f9fafb;
  --risk-low: #22c55e;
  --risk-medium: #f59e0b;
  --risk-high: #ef4444;
}

[data-testid="stSidebar"] {
  background-color: var(--card-bg);
  border-right: 1px solid var(--border);
}

.stButton > button[kind="primary"] {
  background-color: var(--primary);
  border-color: var(--primary);
}

.stButton > button[kind="primary"]:hover {
  background-color: #1565a0;
  border-color: #1565a0;
}

.metric-card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px;
  margin: 8px 0;
}

.risk-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 9999px;
  font-weight: 600;
  font-size: 0.875rem;
}

.risk-low { background: #dcfce7; color: #166534; }
.risk-medium { background: #fef3c7; color: #92400e; }
.risk-high { background: #fee2e2; color: #991b1b; }

.prediction-fraud { color: var(--danger); font-weight: 700; }
.prediction-not-fraud { color: var(--success); font-weight: 700; }

.explanation-table td, .explanation-table th {
  padding: 8px 12px;
  border-bottom: 1px solid var(--border);
}

.explanation-table th { background: var(--card-bg); }

.stDataFrame { border: 1px solid var(--border); border-radius: 8px; }

/* Hide Streamlit default footer/menu */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)

# Title and description
st.title("🔍 AI-Based Financial Fraud Detection")
st.caption("Analyze simulated mobile-money transactions for fraud risk. Built for academic demonstration using PaySim data.")

# Sidebar: API configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    api_base = st.text_input(
        "API Base URL",
        value=os.getenv(
            "FRONTEND_API_BASE_URL", "http://localhost:8000/api/v1"
        ),
        help="FastAPI backend base URL (update if deployed)",
    )
    st.session_state["api_base_url"] = api_base.rstrip("/")

    st.divider()
    st.markdown("**Quick Actions**")
    if st.button("🔄 Check API Health", use_container_width=True):
        st.session_state["trigger_health_check"] = True

    st.divider()
    st.markdown("---")
    st.caption("**Navigation**")
    st.page_link("pages/1_Single_Transaction.py", label="📝 Single Transaction", icon="📝")
    st.page_link("pages/2_Batch_Analysis.py", label="📊 Batch Analysis", icon="📊")
    st.page_link("pages/3_History.py", label="📜 History", icon="📜")
    st.page_link("pages/4_Model_Metrics.py", label="📈 Model Metrics", icon="📈")

# Health check trigger
if st.session_state.get("trigger_health_check"):
    st.session_state["trigger_health_check"] = False
    import requests
    try:
        r = requests.get(f"{api_base}/health", timeout=5)
        if r.status_code == 200:
            data = r.json()
            if data.get("model_loaded"):
                st.success(f"✅ API healthy — Model: {data.get('model_name', 'loaded')}")
            else:
                st.warning("⚠️ API up but model not loaded")
        else:
            st.error(f"❌ Health check failed: {r.status_code}")
    except Exception as e:
        st.error(f"❌ Cannot reach API: {e}")

# Main content: overview cards
st.subheader("System Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
    <div class="metric-card">
        <h4 style="margin: 0 0 8px;">📝 Single Transaction</h4>
        <p style="margin: 0; color: var(--muted);">Enter transaction details and get instant fraud probability, risk score, and SHAP explanation.</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
    <div class="metric-card">
        <h4 style="margin: 0 0 8px;">📊 Batch Analysis</h4>
        <p style="margin: 0; color: var(--muted);">Upload a CSV file with multiple transactions. View summary analytics and download results.</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
    <div class="metric-card">
        <h4 style="margin: 0 0 8px;">📜 History & Feedback</h4>
        <p style="margin: 0; color: var(--muted);">Review past predictions, add reviewer feedback, and track decisions over time.</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

st.divider()

# Quick start guide
st.subheader("Quick Start")
st.markdown(
    """
1. **Ensure the backend is running:** `uvicorn app.backend.main:app --reload` (port 8000)
2. **Single Transaction:** Go to **Single Transaction** page, fill the form, click **Predict**
3. **Batch Analysis:** Go to **Batch Analysis**, upload a CSV with required columns
4. **History:** View saved predictions and add reviewer feedback
5. **Model Metrics:** See held-out test set evaluation (precision, recall, F1, PR-AUC, confusion matrix)

**Required CSV columns:** `type`, `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest`
"""
)

st.divider()

# Dataset & model info
with st.expander("📚 Dataset & Model Information"):
    st.markdown(
        """
**Dataset:** PaySim (simulated mobile money) — Kaggle `ealaxi/paysim1`
**Target:** `isFraud` (0.129% fraud rate, imbalance ratio 773:1)
**Model:** XGBoost with `scale_pos_weight` for class imbalance
**Features (6):** `type` (one-hot encoded), `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest`
**Excluded:** `nameOrig`, `nameDest` (identifiers), `isFlaggedFraud` (leakage), `step` (used only for temporal split)
**Explainability:** SHAP TreeExplainer (best-effort; failure doesn't block prediction)
**Threshold:** 0.9819 (tuned on validation set)
**Risk categories:** Low (0–30), Medium (31–70), High (71–100)
"""
    )