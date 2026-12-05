# Development Checklist — AI-Based Financial Fraud Detection System

> Track progress against Implementation Plan phases. Update status as work completes.

---

## Phase 0 — Project Setup

| Task | Status | Notes |
|------|--------|-------|
| Initialize Git repository | ✅ | `git init` |
| Create folder structure | ✅ | Done via setup |
| Create Python 3.14 virtual environment | ✅ | Conda env `fraud-detection` (Python 3.14.6, 64-bit CPython) |
| Install dependencies from `requirements.txt` | ✅ | Verified & installed in Conda env `fraud-detection` |
| Add `.gitignore` | ✅ | Created |
| Add `.env.example` | ✅ | Created |
| Verify FastAPI runs (`uvicorn app.backend.main:app --reload`) | ☐ | After backend scaffold |
| Verify Streamlit runs (`streamlit run app/frontend/Home.py`) | ☐ | After frontend scaffold |

---

## Phase 1 — Dataset Study

| Task | Status | Notes |
|------|--------|-------|
| Download PaySim dataset (verify academic-use terms) | ✅ | Source: Kaggle ealaxi/paysim1 (uploader = Edgar Alonso Lopez-Rojas, PaySim author). File: `PS_20174392719_1491204439457_log.csv` (~494 MB, 6,362,620 rows × 11 cols). License panel requires manual browser verification (classifier outage blocked automated extraction). |
| Inspect schema, dtypes, missing values, duplicates | ✅ | Documented in EDA_REPORT.md §1 and DATASET.md §4. 0 missing, 0 duplicates, dtypes verified. |
| Confirm target column is `isFraud` | ✅ | Confirmed: 8,213 fraud rows (0.1291%), `isFraud` is the sole target. |
| Analyze class distribution (imbalance ratio) | ✅ | Imbalance ratio 773.7 : 1 (non-fraud : fraud). Documented in EDA_REPORT.md §2 and DATASET.md §6. |
| Finalize model input features (document exclusions) | ✅ | FEATURE_CONTRACT.md §2: 6 features approved (type, amount, 4 balances). Excluded: `nameOrig` (ID), `nameDest` (ID, 37% test overlap), `isFlaggedFraud` (leakage — rule-derived, 0.58% coverage), `step` (excluded from model inputs per user approval; used only for internal time-aware split). |
| Document feature list in TRD/PRD alignment | ✅ | TRD §5.2 already anticipates all Phase 1 decisions (target, candidate features, exclusions, `step` conditional). No TRD changes needed. |

**Deliverable:** Data understanding report (markdown in `docs/`) — **COMPLETE:** DATASET.md, EDA_REPORT.md, FEATURE_CONTRACT.md

---

## Phase 2 — ML Pipeline

| Task | Status | Notes |
|------|--------|-------|
| Build reusable preprocessing (`app/ml/preprocessing.py`) | ☐ | Shared by training + inference |
| Implement categorical encoding for `type` | ☐ | Consistent between train/infer |
| Implement derived features (balance diffs, etc.) | ☐ | Must be reproducible at inference |
| Split data (time-aware using `step` where feasible) | ☐ | Document split method |
| Fit encoders/scalers ONLY on training data | ☐ | Critical: no leakage |
| Train baseline model (Logistic Regression) | ☐ | Comparison reference |
| Train XGBoost model with class weights | ☐ | `scale_pos_weight` or `class_weight` |
| Handle imbalance using training data only | ☐ | No resampling of val/test |
| Tune classification threshold on validation set | ☐ | Do not assume 0.5 |
| Evaluate on held-out test set | ☐ | Precision, Recall, F1, PR-AUC, Confusion Matrix |
| Save model + preprocessor + metadata (Joblib) | ☐ | `models/fraud_model.joblib`, `models/preprocessor.joblib`, `models/metadata.json` |
| Record all training config in metadata | ☐ | Algorithm, version, features, thresholds, split, metrics, date |

**Deliverable:** Trained artifacts + evaluation metrics report

---

## Phase 3 — Backend API

| Task | Status | Notes |
|------|--------|-------|
| Create FastAPI app (`app/backend/main.py`) | ☐ | Load model at startup |
| Add health endpoint (`GET /health`) | ☐ | Reports API + model readiness |
| Define Pydantic schemas (`app/backend/schemas/`) | ☐ | Request/response for predict, batch, history, feedback |
| Implement single prediction endpoint (`POST /predict`) | ☐ | Validate, preprocess, predict, score, explain, persist |
| Implement batch prediction endpoint (`POST /predict/batch`) | ☐ | Chunked processing, row limit |
| Implement risk score + category mapping | ☐ | Configurable thresholds from env |
| Add validation + exception handling | ☐ | 422 for schema, 4xx for data, 5xx for server |
| Implement transactions history (`GET /transactions`) | ☐ | Pagination |
| Implement single transaction retrieval (`GET /transactions/{id}`) | ☐ | |
| Implement feedback endpoint (`PATCH /transactions/{id}/feedback`) | ☐ | |
| Implement model metrics endpoint (`GET /model/metrics`) | ☐ | Return stored evaluation summary |
| Add CORS middleware for Streamlit origin | ☐ | |

**Deliverable:** Runnable FastAPI service with all endpoints

---

## Phase 4 — Explainability

| Task | Status | Notes |
|------|--------|-------|
| Add SHAP TreeExplainer initialization | ☐ | Load with model at startup |
| Create explanation service (`app/ml/explain.py`) | ☐ | Top-K features, direction (increase/decrease fraud) |
| Return compact explanation structure | ☐ | e.g., `[{"feature": "...", "impact": "increased fraud estimate"}]` |
| Verify feature names match preprocessing output | ☐ | |
| Ensure prediction works if SHAP fails (graceful degradation) | ☐ | Explanation marked unavailable, not error |

**Deliverable:** SHAP explanations integrated, non-blocking

---

## Phase 5 — Frontend Behavior (Visual Design Separate)

| Task | Status | Notes |
|------|--------|-------|
| Create Streamlit app shell (`app/frontend/Home.py`) | ☐ | Navigation, config |
| Add single transaction input form | ☐ | All required fields, validation feedback |
| Add result display (label, probability, score, category, explanation) | ☐ | Clear visual hierarchy |
| Add CSV upload + validation feedback | ☐ | Show missing columns, invalid rows |
| Add batch results table + CSV download | ☐ | |
| Add summary analytics (counts, risk distribution) | ☐ | Plotly charts |
| Add transaction history view | ☐ | From `/transactions` |
| Add reviewer feedback UI | ☐ | Mark reviewed, add note |
| Apply visual design (after user provides direction) | ☐ | Separate design step |

**Deliverable:** Functional frontend for all user journeys

---

## Phase 6 — Database

| Task | Status | Notes |
|------|--------|-------|
| Create SQLite tables (`transactions`, `review_feedback`) | ☐ | Per TRD §7 schema |
| Add SQLAlchemy models + session management | ☐ | `app/backend/database/` |
| Implement prediction persistence | ☐ | On successful predict |
| Implement history retrieval | ☐ | With pagination |
| Implement feedback update | ☐ | |
| Handle DB-unavailable errors gracefully | ☐ | Don't crash prediction |

**Deliverable:** Persistent history + feedback working

---

## Phase 7 — Integration

| Task | Status | Notes |
|------|--------|-------|
| Connect Streamlit to FastAPI (all endpoints) | ☐ | Use `FRONTEND_API_BASE_URL` |
| Test complete single-transaction flow | ☐ | |
| Test complete CSV batch flow | ☐ | |
| Test invalid data handling (UI + API) | ☐ | |
| Add loading states for async operations | ☐ | |
| Verify batch limits enforced | ☐ | |
| Check response times acceptable for demo | ☐ | |

**Deliverable:** End-to-end working application

---

## Phase 8 — Testing & Polish

| Task | Status | Notes |
|------|--------|-------|
| Run unit tests (`pytest tests/unit`) | ☐ | |
| Run API/integration tests (`pytest tests/integration`) | ☐ | |
| Manual single-transaction UI test | ☐ | |
| Manual valid/invalid CSV tests | ☐ | |
| Verify history + feedback | ☐ | |
| Generate model evaluation metrics report | ☐ | From held-out test set |
| Record defects + retest fixes | ☐ | |
| Performance spot-checks | ☐ | Single predict, batch, model load |

**Deliverable:** Test report (per Testing.md template)

---

## Phase 9 — Deployment & Submission

| Task | Status | Notes |
|------|--------|-------|
| Document local setup from clean environment | ☐ | `DEPLOYMENT.md` or README |
| Verify model artifacts load on fresh clone | ☐ | |
| Verify backend health check passes | ☐ | |
| Verify frontend reaches backend | ☐ | |
| Verify single + batch predictions work | ☐ | |
| Configure environment variables | ☐ | |
| Confirm no secrets/local DBs committed | ☐ | |
| Document known limitations | ☐ | In README or separate file |
| Capture demo screenshots | ☐ | For college submission |
| Optional: Deploy to Streamlit Cloud + Render | ☐ | After local stable |

**Deliverable:** Submission-ready project

---

## Cross-Cutting Concerns (Ongoing)

| Concern | Status | Notes |
|---------|--------|-------|
| Git commits: meaningful messages, review diffs | ☐ | |
| No hardcoded predictions anywhere | ☐ | |
| Type hints on all public functions | ☐ | |
| Configurable values in `.env`, not source | ☐ | |
| Shared preprocessing used by train + infer | ☐ | |
| No data leakage in training pipeline | ☐ | |
| Clear error messages for users | ☐ | |
| Documentation updated with decisions | ☐ | |

---

## Legend

- ☐ Not Started
- 🔄 In Progress
- ⚠️ Blocked
- ✅ Done

> Update this checklist as you complete each task. Commit the updated file with each milestone.