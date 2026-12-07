"""Streamlit page — Batch Transaction Analysis."""

import io
import json
import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="Batch Analysis", page_icon="📊", layout="wide")

API_BASE = st.session_state.get("api_base_url", "http://localhost:8000/api/v1")

REQUIRED_COLUMNS = [
    "type",
    "amount",
    "oldbalanceOrg",
    "newbalanceOrig",
    "oldbalanceDest",
    "newbalanceDest",
]

def call_batch_predict(transactions: list[dict], save_history: bool) -> dict:
    """Call the /predict/batch endpoint."""
    response = requests.post(
        f"{API_BASE}/predict/batch",
        json={"transactions": transactions},
        params={"save_history": save_history},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def validate_dataframe(df: pd.DataFrame) -> list[str]:
    """Validate uploaded DataFrame. Returns list of error messages."""
    errors = []

    # Check required columns
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        errors.append(f"Missing required columns: {', '.join(sorted(missing))}")

    # Check for empty dataframe
    if df.empty:
        errors.append("CSV file is empty")
        return errors

    # Check for valid transaction types
    valid_types = {"PAYMENT", "TRANSFER", "CASH_OUT", "DEBIT", "CASH_IN"}
    if "type" in df.columns:
        invalid_types = set(df["type"].unique()) - valid_types
        if invalid_types:
            errors.append(f"Invalid transaction types: {', '.join(sorted(invalid_types))}. Valid: {', '.join(sorted(valid_types))}")

    # Check numeric columns for non-null
    numeric_cols = ["amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest"]
    for col in numeric_cols:
        if col in df.columns:
            null_count = df[col].isna().sum()
            if null_count > 0:
                errors.append(f"Column '{col}' has {null_count} missing values")
            # Check for negative values where not allowed
            if (df[col] < 0).any():
                errors.append(f"Column '{col}' contains negative values (not allowed)")

    # Check amount > 0
    if "amount" in df.columns:
        if (df["amount"] <= 0).any():
            errors.append("Column 'amount' must be > 0")

    return errors


def render_risk_badge(category: str) -> str:
    """Return HTML for risk category badge."""
    classes = {
        "Low": "risk-low",
        "Medium": "risk-medium",
        "High": "risk-high",
    }
    return f'<span class="risk-badge {classes.get(category, "")}">{category}</span>'


def render_prediction_label(label: str) -> str:
    """Return HTML for prediction label."""
    cls = "prediction-fraud" if label == "FRAUD" else "prediction-not-fraud"
    return f'<span class="{cls}">{label}</span>'


# Page title
st.title("📊 Batch Transaction Analysis")
st.caption("Upload a CSV file with multiple transactions for bulk fraud analysis.")

# File upload
st.subheader("📁 Upload CSV File")
st.markdown("""
**Required columns:** `type`, `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest`

**Transaction types:** PAYMENT, TRANSFER, CASH_OUT, DEBIT, CASH_IN

**Maximum:** 10,000 rows, 10 MB file size
""")

uploaded_file = st.file_uploader(
    "Choose CSV file",
    type=["csv"],
    help="Upload a CSV with the required transaction columns",
)

save_history = st.checkbox("Save to History", value=True, help="Persist all predictions for later review")

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.info(f"📄 Loaded {len(df)} rows × {len(df.columns)} columns")

        # Show preview
        with st.expander("🔍 Preview Data (first 10 rows)", expanded=True):
            st.dataframe(df.head(10), use_container_width=True)

        # Validate
        errors = validate_dataframe(df)

        if errors:
            st.error("❌ Validation failed:")
            for err in errors:
                st.markdown(f"- {err}")
        else:
            st.success("✅ CSV validation passed")

            # Check row limit
            if len(df) > 10000:
                st.warning(f"⚠️ File has {len(df)} rows. Only first 10,000 will be processed.")
                df = df.head(10000)

            if st.button("🔮 Analyze Batch", type="primary", use_container_width=True):
                # Convert to list of dicts
                transactions = df[REQUIRED_COLUMNS].to_dict(orient="records")

                with st.spinner(f"Analyzing {len(transactions)} transactions..."):
                    try:
                        result = call_batch_predict(transactions, save_history)

                        # Store in session
                        st.session_state["last_batch_result"] = result
                        st.session_state["last_batch_df"] = df
                        st.success(f"✅ Batch analysis complete — {result['summary']['total']} transactions processed")

                    except requests.exceptions.HTTPError as e:
                        if e.response.status_code == 422:
                            detail = e.response.json().get("detail", "Validation error")
                            st.error(f"❌ Invalid input: {detail}")
                        elif e.response.status_code == 503:
                            st.error("❌ Model not loaded. Please check backend health.")
                        else:
                            st.error(f"❌ API error: {e.response.status_code} — {e.response.text}")
                    except requests.exceptions.ConnectionError:
                        st.error("❌ Cannot connect to backend. Check API Base URL in sidebar.")
                    except Exception as e:
                        st.error(f"❌ Unexpected error: {e}")

    except pd.errors.EmptyDataError:
        st.error("❌ CSV file is empty")
    except pd.errors.ParserError as e:
        st.error(f"❌ Failed to parse CSV: {e}")
    except Exception as e:
        st.error(f"❌ Error reading file: {e}")

# Display results
if "last_batch_result" in st.session_state:
    result = st.session_state["last_batch_result"]
    df = st.session_state.get("last_batch_df")

    st.divider()
    st.subheader("📈 Batch Results Summary")

    summary = result["summary"]

    # Summary metrics
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total", summary["total"])
    with col2:
        st.metric("Fraud", summary["fraud"], delta=f"{summary['fraud']/summary['total']*100:.1f}%")
    with col3:
        st.metric("Not Fraud", summary["not_fraud"])
    with col4:
        st.metric("High Risk", summary["by_risk_category"]["High"])
    with col5:
        st.metric("Medium Risk", summary["by_risk_category"]["Medium"])

    # Risk distribution chart
    st.subheader("Risk Distribution")
    risk_df = pd.DataFrame({
        "Category": ["Low", "Medium", "High"],
        "Count": [
            summary["by_risk_category"]["Low"],
            summary["by_risk_category"]["Medium"],
            summary["by_risk_category"]["High"],
        ],
    })
    colors = ["#22c55e", "#f59e0b", "#ef4444"]

    fig = go.Figure(go.Bar(
        x=risk_df["Category"],
        y=risk_df["Count"],
        marker_color=colors,
        text=risk_df["Count"],
        textposition="outside",
    ))
    fig.update_layout(
        title="Transactions by Risk Category",
        xaxis_title="Risk Category",
        yaxis_title="Count",
        height=300,
        template="plotly_white",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Fraud probability distribution
    st.subheader("Fraud Probability Distribution")
    probs = [r["probability_pct"] for r in result["results"]]

    fig2 = go.Figure()
    fig2.add_trace(go.Histogram(
        x=probs,
        nbinsx=30,
        marker_color="#1f77b4",
        opacity=0.7,
    ))
    # Add threshold line
    threshold_pct = 0.9818764925003052 * 100
    fig2.add_vline(
        x=threshold_pct,
        line_dash="dash",
        line_color="#ef4444",
        annotation_text=f"Threshold ({threshold_pct:.1f}%)",
        annotation_position="top right",
    )
    fig2.update_layout(
        title="Fraud Probability Distribution",
        xaxis_title="Fraud Probability (%)",
        yaxis_title="Count",
        height=300,
        template="plotly_white",
    )
    st.plotly_chart(fig2, use_container_width=True)

    # Results table
    st.subheader("📋 Detailed Results")

    # Build display dataframe
    display_rows = []
    for i, r in enumerate(result["results"]):
        row = {
            "Row": i + 1,
            "Type": r["label"] if r["label"] == "FRAUD" else "NOT_FRAUD",
            "Prediction": r["label"],
            "Probability (%)": f"{r['probability_pct']:.2f}",
            "Risk Score": r["risk_score"],
            "Risk Category": r["risk_category"],
        }
        if df is not None and i < len(df):
            for col in REQUIRED_COLUMNS:
                row[col] = df.iloc[i][col]
        display_rows.append(row)

    display_df = pd.DataFrame(display_rows)

    # Color the risk category
    def style_risk_cat(val):
        if val == "High":
            return "background-color: #fee2e2; color: #991b1b"
        elif val == "Medium":
            return "background-color: #fef3c7; color: #92400e"
        elif val == "Low":
            return "background-color: #dcfce7; color: #166534"
        return ""

    def style_prediction(val):
        if val == "FRAUD":
            return "background-color: #fee2e2; color: #991b1b; font-weight: bold"
        return "background-color: #dcfce7; color: #166534; font-weight: bold"

    styled = display_df.style.map(style_risk_cat, subset=["Risk Category"]).map(style_prediction, subset=["Prediction"])

    st.dataframe(
        styled,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Row": st.column_config.NumberColumn("Row", width="small"),
            "Type": st.column_config.TextColumn("Txn Type", width="small"),
            "Prediction": st.column_config.TextColumn("Prediction", width="small"),
            "Probability (%)": st.column_config.TextColumn("Fraud %", width="small"),
            "Risk Score": st.column_config.NumberColumn("Risk Score", width="small"),
            "Risk Category": st.column_config.TextColumn("Risk", width="small"),
        },
    )

    # Download results
    st.divider()
    st.subheader("💾 Download Results")

    # Prepare CSV for download
    download_df = pd.DataFrame([
        {
            "row_index": i + 1,
            "type": r.get("label", "NOT_FRAUD") if i < len(df) else "N/A",
            "prediction": r["label"],
            "probability": r["probability"],
            "probability_pct": r["probability_pct"],
            "risk_score": r["risk_score"],
            "risk_category": r["risk_category"],
            **({col: df.iloc[i][col] for col in REQUIRED_COLUMNS} if df is not None and i < len(df) else {}),
        }
        for i, r in enumerate(result["results"])
    ])

    csv = download_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Results as CSV",
        data=csv,
        file_name=f"fraud_batch_results_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # Save confirmation
    if result.get("results") and result["results"][0].get("prediction_id"):
        saved_count = sum(1 for r in result["results"] if r.get("prediction_id"))
        st.success(f"💾 Saved {saved_count} predictions to history")
