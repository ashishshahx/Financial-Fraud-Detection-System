"""Streamlit page — Single Transaction Analysis."""

import json
import requests
import streamlit as st

st.set_page_config(page_title="Single Transaction", page_icon="📝", layout="wide")

API_BASE = st.session_state.get("api_base_url", "http://localhost:8000/api/v1")


def call_predict(transaction: dict, save_history: bool) -> dict:
    """Call the /predict endpoint."""
    response = requests.post(
        f"{API_BASE}/predict",
        json=transaction,
        params={"save_history": save_history},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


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
st.title("📝 Single Transaction Analysis")
st.caption("Enter transaction details to get fraud probability, risk score, and SHAP explanation.")

# Input form
with st.form("single_transaction_form", clear_on_submit=False):
    st.subheader("Transaction Details")

    col1, col2 = st.columns(2)

    with col1:
        txn_type = st.selectbox(
            "Transaction Type *",
            options=["PAYMENT", "TRANSFER", "CASH_OUT", "DEBIT", "CASH_IN"],
            index=1,
            help="Type of mobile-money transaction",
        )
        amount = st.number_input(
            "Amount *",
            min_value=0.01,
            value=1000.0,
            step=10.0,
            format="%.2f",
            help="Transaction amount in local currency",
        )
        oldbalanceOrg = st.number_input(
            "Origin Balance Before *",
            min_value=0.0,
            value=5000.0,
            step=10.0,
            format="%.2f",
            help="Origin account balance before transaction",
        )

    with col2:
        newbalanceOrig = st.number_input(
            "Origin Balance After *",
            min_value=0.0,
            value=4000.0,
            step=10.0,
            format="%.2f",
            help="Origin account balance after transaction",
        )
        oldbalanceDest = st.number_input(
            "Destination Balance Before *",
            min_value=0.0,
            value=2000.0,
            step=10.0,
            format="%.2f",
            help="Destination account balance before transaction",
        )
        newbalanceDest = st.number_input(
            "Destination Balance After *",
            min_value=0.0,
            value=3000.0,
            step=10.0,
            format="%.2f",
            help="Destination account balance after transaction",
        )

    st.divider()

    col_save, col_submit = st.columns([1, 3])
    with col_save:
        save_history = st.checkbox("Save to History", value=True, help="Persist this prediction for later review")
    with col_submit:
        submitted = st.form_submit_button("🔮 Predict", type="primary", use_container_width=True)

# Process prediction
if submitted:
    transaction = {
        "type": txn_type,
        "amount": amount,
        "oldbalanceOrg": oldbalanceOrg,
        "newbalanceOrig": newbalanceOrig,
        "oldbalanceDest": oldbalanceDest,
        "newbalanceDest": newbalanceDest,
    }

    # Client-side validation
    errors = []
    if newbalanceOrig > oldbalanceOrg and txn_type in ["TRANSFER", "PAYMENT", "CASH_OUT", "DEBIT"]:
        errors.append("Origin balance after should not exceed balance before for outgoing transactions")
    if newbalanceDest < oldbalanceDest and txn_type in ["TRANSFER", "PAYMENT", "CASH_IN"]:
        errors.append("Destination balance after should not be less than balance before for incoming transactions")

    if errors:
        for err in errors:
            st.warning(f"⚠️ {err}")
        # Still allow prediction but warn user

    with st.spinner("Analyzing transaction..."):
        try:
            result = call_predict(transaction, save_history)

            # Store result in session for display
            st.session_state["last_prediction"] = result
            st.success("✅ Prediction complete")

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

# Display results
if "last_prediction" in st.session_state:
    result = st.session_state["last_prediction"]

    st.divider()
    st.subheader("📊 Prediction Result")

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Prediction",
            result["label"],
            delta=None,
            help="FRAUD or NOT_FRAUD based on tuned threshold",
        )

    with col2:
        st.metric(
            "Fraud Probability",
            f"{result['probability_pct']:.2f}%",
            help="Model's estimated probability of fraud",
        )

    with col3:
        st.metric(
            "Risk Score",
            f"{result['risk_score']}/100",
            help="Normalized risk score (0–100)",
        )

    with col4:
        st.markdown(f"**Risk Category:** {render_risk_badge(result['risk_category'])}", unsafe_allow_html=True)

    # Explanation
    if result.get("explanation"):
        exp = result["explanation"]
        st.divider()
        st.subheader("🔍 SHAP Explanation")
        st.caption(f"Base value (expected probability): {exp['base_value']:.4f}")

        if exp.get("note"):
            st.info(f"ℹ️ {exp['note']}")

        if exp["features"]:
            # Build explanation table
            rows = []
            for f in exp["features"]:
                direction = "🔺 Increases fraud risk" if f["contribution"] > 0 else "🔻 Decreases fraud risk"
                rows.append({
                    "Feature": f["feature"],
                    "Value": f"{f['value']:.4f}",
                    "Contribution": f"{f['contribution']:+.6f}",
                    "Direction": direction,
                })

            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Feature": st.column_config.TextColumn("Feature", width="medium"),
                    "Value": st.column_config.TextColumn("Value", width="small"),
                    "Contribution": st.column_config.TextColumn("SHAP Contribution", width="medium"),
                    "Direction": st.column_config.TextColumn("Direction", width="medium"),
                },
            )

            # Bar chart of contributions
            import plotly.graph_objects as go

            features = [f["feature"] for f in exp["features"]]
            contributions = [f["contribution"] for f in exp["features"]]
            colors = ["#ef4444" if c > 0 else "#22c55e" for c in contributions]

            fig = go.Figure(go.Bar(
                x=contributions,
                y=features,
                orientation="h",
                marker_color=colors,
                text=[f"{c:+.4f}" for c in contributions],
                textposition="outside",
            ))
            fig.update_layout(
                title="Feature Contributions to Fraud Probability",
                xaxis_title="SHAP Contribution (positive = more fraud likely)",
                yaxis_title="",
                height=300,
                margin=dict(l=120, r=20, t=40, b=40),
                template="plotly_white",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No feature contributions available.")
    else:
        st.info("ℹ️ SHAP explanation not available for this prediction.")

    # Raw JSON for debugging
    with st.expander("🔧 Raw Response (Debug)"):
        st.json(result)

    # Save confirmation
    if result.get("prediction_id"):
        st.success(f"💾 Saved to history (ID: {result['prediction_id'][:8]}...)")