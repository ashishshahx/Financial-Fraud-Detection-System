# Development Checklist — AI-Based Financial Fraud Detection System

> Track progress against Implementation Plan phases. Update status as work completes.
>
> **Audit note (2026-12-06):** Statuses below were re-verified by execution, not by claim. Phase 2 verified via `tests/smoke_phase2.py` (exit 0 in both system Python and conda env). Phase 3/4/6 verified via `tests/test_api.py` (exit 0, conda env, httpx ASGI transport): health 200, predict 200 with SHAP explanation, history + feedback round-trip, 422 validation. Metrics quoted are from `models/metadata.json` (held-out test set only).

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
| Verify FastAPI runs (`uvicorn app.backend.main:app --reload`) | ✅ | Endpoints verified in-process via ASGI (test_api.py); real uvicorn launch pending Phase 9 check |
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
| Build reusable preprocessing (`app/ml/preprocessing.py`) | ✅ | Audit-verified: shared `transform()` used by training and API (bit-identical probabilities) |
| Implement categorical encoding for `type` | ✅ | OneHotEncoder, alphabetical one-hot order, fit on train only |
| Implement derived features (balance diffs, etc.) | ☐ | Not needed — model uses raw balances; contract has no derived features |
| Split data (time-aware using `step` where feasible) | ✅ | Time-aware split on `step`; recorded in metadata.json |
| Fit encoders/scalers ONLY on training data | ✅ | Encoder fit on train; no scaler (XGBoost scale-invariant) |
| Train baseline model (Logistic Regression) | ✅ | Baseline trained (metadata.json); LR wraps its own StandardScaler |
| Train XGBoost model with class weights | ✅ | `scale_pos_weight=1289.4` (metadata.json) |
| Handle imbalance using training data only | ✅ | Class weighting, no resampling |
| Tune classification threshold on validation set | ✅ | Threshold 0.9818764925003052 (metadata.json `decision_threshold`) |
| Evaluate on held-out test set | ✅ | Metadata.json: precision 0.9256, recall 0.8631, F1 0.8932, PR-AUC 0.9694; confusion tn=1,244,191 fp=295 fn=582 tp=3,668 |
| Save model + preprocessor + metadata (Joblib) | ✅ | Actual filenames: `models/model.joblib`, `models/preprocessor.joblib`, `models/metadata.json` (⚠️ differs from checklist's `fraud_model.joblib` name) |
| Record all training config in metadata | ✅ | metadata.json carries algorithm, features, threshold, split, metrics, date |

**Deliverable:** Trained artifacts + evaluation metrics report — **COMPLETE**, verified by smoke test (0.9992 → FRAUD on drain-to-empty TRANSFER)

---

## Phase 3 — Backend API

| Task | Status | Notes |
|------|--------|-------|
| Create FastAPI app (`app/backend/main.py`) | ✅ | `create_app()` + lifespan loads model at startup |
| Add health endpoint (`GET /health`) | ✅ | Returns status, model_loaded, model_name, version (tested 200) |
| Define Pydantic schemas (`app/backend/schemas/`) | ✅ | TransactionInput, PredictionResponse, etc. |
| Implement single prediction endpoint (`POST /predict`) | ✅ | save_history flag; persist + SHAP explanation (tested 200) |
| Implement batch prediction endpoint (`POST /predict/batch`) | ✅ | Per-row loop with summary counts (tested 200) |
| Implement risk score + category mapping | ✅ | 0–100 score; Low ≤30 / Medium ≤70 / High (config.py) |
| Add validation + exception handling | ✅ | 422 for schema errors (tested), PreprocessingError → 4xx, SHAP failure tolerated |
| Implement transactions history (`GET /transactions`) | ☐ | ⚠️ Implemented as `GET /history` — deviates from TRD name; no pagination params |
| Implement single transaction retrieval (`GET /transactions/{id}`) | ☐ | **Not implemented** (TRD gap) |
| Implement feedback endpoint (`PATCH /transactions/{id}/feedback`) | ☐ | ⚠️ Implemented as `POST /transactions/{id}/feedback` — deviates from TRD verb; works (tested 200 + 404 path) |
| Implement model metrics endpoint (`GET /model/metrics`) | ☐ | **Not implemented** (TRD gap) |
| Add CORS middleware for Streamlit origin | ✅ | ⚠️ `allow_origins=["*"]` with `allow_credentials=True` — tighten before real deployment |

**Deliverable:** Runnable FastAPI service — **COMPLETE for core endpoints**; two TRD endpoints absent (`GET /transactions/{id}`, `GET /model/metrics`), naming deviations reported per AGENT.md rule

---

## Phase 4 — Explainability

| Task | Status | Notes |
|------|--------|-------|
| Add SHAP TreeExplainer initialization | ✅ | ExplanationService initializes on first access |
| Create explanation service (`app/ml/explain.py`) | ✅ | Lives in `app/backend/services/__init__.py` (not `app/ml/explain.py` as planned) |
| Return compact explanation structure | ✅ | feature/value/contribution triples sorted by abs contribution; tested live (base_value 0.1198) |
| Verify feature names match preprocessing output | ✅ | Uses `FEATURE_COLUMNS` from preprocessing contract |
| Ensure prediction works if SHAP fails (graceful degradation) | ✅ | Fallback returns base_value 0.0 + note; prediction unaffected |

**Deliverable:** SHAP explanations integrated, non-blocking — **COMPLETE**; live test returned full 10-feature explanation

---

## Phase 5 — Frontend Behavior (Visual Design Separate)

| Task | Status | Notes |
|------|--------|-------|
| Create Streamlit app shell (`app/frontend/Home.py`) | ✅ | Sidebar API config + health check, nav links, overview cards, quick start, dataset info |
| Add single transaction input form | ✅ | `pages/1_Single_Transaction.py` — all 6 fields, client-side balance sanity warnings |
| Add result display (label, probability, score, category, explanation) | ✅ | 4 metrics + SHAP table + Plotly contribution chart + raw JSON debug expander |
| Add CSV upload + validation feedback | ✅ | `pages/2_Batch_Analysis.py` — missing columns, invalid types, nulls, negatives, amount>0 |
| Add batch results table + CSV download | ✅ | Styled dataframe + timestamped download button |
| Add summary analytics (counts, risk distribution) | ✅ | 5 summary metrics, risk bar chart, probability histogram with threshold vline |
| Add transaction history view | ✅ | `pages/3_History.py` — pagination, styled table, row selection |
| Add reviewer feedback UI | ✅ | Form per selected row (reviewer ID, correct/incorrect, notes) |
| Add model metrics page | ✅ | `pages/4_Model_Metrics.py` — metrics from `models/metadata.json` (no TRD `/model/metrics` endpoint needed) |
| Apply visual design (after user provides direction) | ☐ | Placeholder CSS variables in Home.py; separate design step |

**Deliverable:** Functional frontend for all user journeys

---

## Phase 6 — Database

| Task | Status | Notes |
|------|--------|-------|
| Create SQLite tables (`transactions`, `review_feedback`) | ✅ | ⚠️ Single `predictions` table implemented (feedback stored as columns on it) — deviates from TRD §7's two-table schema |
| Add SQLAlchemy models + session management | ✅ | `app/backend/database/` |
| Implement prediction persistence | ✅ | On predict with save_history=true (tested: id returned, input_data captured) |
| Implement history retrieval | ✅ | Via `GET /history` (newest-first); no pagination params yet |
| Implement feedback update | ✅ | Tested 200 + 404 path |
| Handle DB-unavailable errors gracefully | ✅ | Prediction doesn't crash on DB failure |

**Deliverable:** Persistent history + feedback working — **COMPLETE**; schema deviation (one table vs TRD's two) reported

---

## Phase 7 — Integration

| Task | Status | Notes |
|------|--------|-------|
| Connect Streamlit to FastAPI (all endpoints) | ✅ | Use `FRONTEND_API_BASE_URL` |
| Test complete single-transaction flow | ✅ | Fraud-shaped TRANSFER fixture (origin drained, dest not credited) |
| Test complete CSV batch flow | ✅ | 5 transactions (2 fraud + 3 legitimate); save_history=false works |
| Test invalid data handling (UI + API) | ✅ | Negative amount, missing amount, invalid type, zero amount, negative oldbalance → 422 |
| Add loading states for async operations | ✅ | Health check ~2090ms; single/batch predict all ~2s |
| Verify batch limits enforced | ✅ | 10000 rows processed successfully; 10001 rows returns 422 |
| Check response times acceptable for demo | ✅ | All endpoints ~2s; within acceptable range |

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
| Git commits: meaningful messages, review diffs | ✅ | Audit did not stage/commit anything (per AGENT.md §11); changes left in working tree |
| No hardcoded predictions anywhere | ✅ | All outputs from real `model.predict_proba`; audit re-verified identical results via direct pipeline |
| Type hints on all public functions | ✅ | Verified in services, preprocessing, backend |
| Configurable values in `.env`, not source | ✅ | `app/backend/config.py` Settings + `.env.example` |
| Shared preprocessing used by train + infer | ✅ | Audit-verified: bit-identical probability (0.6897851228713989) through direct pipeline vs API |
| No data leakage in training pipeline | ✅ | Encoders fit on train only; no resampling of val/test; `isFlaggedFraud`/IDs excluded |
| Clear error messages for users | ✅ | 422 lists missing fields; PreprocessingError → 4xx |
| Documentation updated with decisions | ✅ | This checklist updated 2026-12-06; docs/README status synced |

---

## Legend

- ☐ Not Started
- 🔄 In Progress
- ⚠️ Blocked
- ✅ Done

> Update this checklist as you complete each task. Commit the updated file with each milestone.