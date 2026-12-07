"""Streamlit page — Transaction History with Feedback."""

import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="History", page_icon="📜", layout="wide")

API_BASE = st.session_state.get("api_base_url", "http://localhost:8000/api/v1")


def call_get_history(page: int = 1, page_size: int = 20) -> dict:
    """Call the /history endpoint."""
    response = requests.get(
        f"{API_BASE}/history",
        params={"page": page, "page_size": page_size},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def call_feedback(transaction_id: str, label: str, is_correct: bool, notes: str = "") -> dict:
    """Call the feedback endpoint. is_fraud = reviewer's ground truth."""
    is_fraud = (label == "FRAUD") if is_correct else (label != "FRAUD")
    response = requests.post(
        f"{API_BASE}/history/{transaction_id}/feedback",
        json={"is_fraud": is_fraud, "notes": notes or None},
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
st.title("📜 Transaction History")
st.caption("Review past predictions and add reviewer feedback.")

# Pagination controls
col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    page_size = st.selectbox("Rows per page", [10, 20, 50, 100], index=1)
with col2:
    page = st.number_input("Page", min_value=1, value=st.session_state.get("history_page", 1), step=1)

# Load history
if st.button("🔄 Load History", use_container_width=True) or "history_data" not in st.session_state:
    with st.spinner("Loading history..."):
        try:
            result = call_get_history(page, page_size)
            st.session_state["history_data"] = result
            st.session_state["history_page"] = page
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 503:
                st.error("❌ Model not loaded. Please check backend health.")
            else:
                st.error(f"❌ API error: {e.response.status_code} — {e.response.text}")
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend. Check API Base URL in sidebar.")
        except Exception as e:
            st.error(f"❌ Unexpected error: {e}")

# Display history
if "history_data" in st.session_state:
    data = st.session_state["history_data"]
    items = data.get("items", [])
    total = data.get("total", 0)

    if not items:
        st.info("📭 No predictions saved yet. Use Single Transaction or Batch Analysis with 'Save to History' enabled.")
    else:
        # Pagination info
        st.caption(f"Showing {len(items)} of {total} records (Page {page})")

        # Build display dataframe (item fields per backend HistoryItem schema)
        rows = []
        for item in items:
            input_data = item.get("input_data", {})
            rows.append({
                "ID": item["prediction_id"][:8] + "...",
                "Full ID": item["prediction_id"],
                "Timestamp": item["created_at"],
                "Type": input_data.get("type", ""),
                "Amount": f"{input_data.get('amount', 0):,.2f}",
                "Prediction": item["label"],
                "Probability (%)": f"{item['probability_pct']:.2f}",
                "Risk Score": item["risk_score"],
                "Risk Category": item["risk_category"],
            })

        df = pd.DataFrame(rows)

        # Style function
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

        styled = df.style.map(style_risk_cat, subset=["Risk Category"])\
                         .map(style_prediction, subset=["Prediction"])

        st.dataframe(
            styled,
            use_container_width=True,
            hide_index=True,
            column_config={
                "ID": st.column_config.TextColumn("ID", width="small"),
                "Full ID": None,  # Hide full ID
                "Timestamp": st.column_config.DatetimeColumn("Timestamp", width="medium"),
                "Type": st.column_config.TextColumn("Type", width="small"),
                "Amount": st.column_config.TextColumn("Amount", width="small"),
                "Prediction": st.column_config.TextColumn("Prediction", width="small"),
                "Probability (%)": st.column_config.TextColumn("Fraud %", width="small"),
                "Risk Score": st.column_config.NumberColumn("Risk Score", width="small"),
                "Risk Category": st.column_config.TextColumn("Risk", width="small"),
            },
            on_select="rerun",
            selection_mode="single-row",
        )

        # Feedback section for selected row
        selection = st.session_state.get("selection", {})
        selected_rows = selection.get("rows", [])

        if selected_rows:
            selected_idx = selected_rows[0]
            selected_item = items[selected_idx]

            st.divider()
            st.subheader("📝 Add Reviewer Feedback")

            with st.form(f"feedback_form_{selected_item['prediction_id']}"):
                st.markdown(f"**Transaction:** `{selected_item['prediction_id'][:8]}...` | **Prediction:** {render_prediction_label(selected_item['label'])} | **Risk:** {render_risk_badge(selected_item['risk_category'])}", unsafe_allow_html=True)

                is_correct = st.radio("Prediction Correct?", ["Yes", "No"], horizontal=True)
                notes = st.text_area("Notes (optional)", placeholder="Add any reviewer comments...")

                submitted = st.form_submit_button("Submit Feedback", type="primary")

                if submitted:
                    try:
                        call_feedback(
                            selected_item["prediction_id"],
                            selected_item["label"],
                            is_correct == "Yes",
                            notes.strip()
                        )
                        st.success("✅ Feedback saved!")
                        # Reload history to show updated status
                        st.session_state.pop("history_data", None)
                        st.rerun()
                    except requests.exceptions.HTTPError as e:
                        if e.response.status_code == 404:
                            st.error("❌ Transaction not found")
                        else:
                            st.error(f"❌ Failed to save feedback: {e.response.text}")
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

        # Pagination navigation
        st.divider()
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if page > 1:
                if st.button("⬅️ Previous", use_container_width=True):
                    st.session_state["history_page"] = page - 1
                    st.session_state.pop("history_data", None)
                    st.rerun()
        with col3:
            if len(items) == page_size:
                if st.button("Next ➡️", use_container_width=True):
                    st.session_state["history_page"] = page + 1
                    st.session_state.pop("history_data", None)
                    st.rerun()
