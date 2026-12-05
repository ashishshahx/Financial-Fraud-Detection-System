# AGENT.md — AI-Based Financial Fraud Detection System

> Universal project instructions for AI coding agents. Tool-agnostic — works with Claude Code, Cursor, GitHub Copilot, Gemini, OpenAI Codex, and other AI assistants.

---

## 1. Project Overview

**AI-Based Financial Fraud Detection System** — College-level academic prototype that analyzes simulated financial transactions (PaySim mobile-money data) and estimates fraud probability with risk scoring and SHAP explanations.

- **Type:** Web application (Streamlit frontend + FastAPI backend)
- **Status:** Implementation in progress — ML pipeline, backend API, SHAP explainability, and SQLite persistence are implemented; Streamlit frontend and end-to-end integration remain
- **Scope:** Educational decision-support prototype using simulated data only
- **Non-goals:** No live banking integration, no real customer data, no automatic transaction blocking, no production-grade guarantees

---

## 2. Project Architecture

**Layered architecture:**

```
Presentation Layer     →  Streamlit pages, forms, tables, charts
API Layer              →  FastAPI routes, request/response schemas
Service Layer          →  Validation, preprocessing, prediction, risk scoring, explanation
ML Layer               →  Trained XGBoost model + feature pipeline
Persistence Layer      →  SQLite repository (transactions, review_feedback)
Training Layer         →  Offline scripts (train.py, evaluate.py)
```

**Runtime data flow:**
1. User enters transaction in Streamlit or uploads CSV
2. Streamlit → FastAPI endpoint
3. FastAPI validates request schema (Pydantic)
4. Service applies **identical** feature transformations as training
5. Model returns fraud probability
6. Service converts probability → label + 0–100 risk score (configurable thresholds)
7. SHAP generates explanation (best-effort; failure ≠ prediction failure)
8. Result stored in SQLite (when history enabled)
9. FastAPI returns JSON → Streamlit displays

**Key principle:** Model trained offline. Backend loads saved artifacts once at startup.

---

## 3. Technology Stack

| Layer | Technology | Version/Notes |
|-------|------------|---------------|
| Language | Python | 3.14 (64-bit CPython) |
| Frontend | Streamlit | + custom CSS (design pending) |
| Backend | FastAPI + Uvicorn | REST API with Pydantic schemas |
| ML Training | scikit-learn, XGBoost, imbalanced-learn | Offline training only |
| Explainability | SHAP | TreeExplainer for XGBoost |
| Data Processing | Pandas, NumPy | |
| Database | SQLite | File-based, local persistence |
| Visualization | Plotly | Charts in frontend |
| Model Persistence | Joblib | Save/load trained artifacts |
| Testing | Pytest, Postman | Unit, integration, manual API checks |
| Version Control | Git, GitHub | |
| Deployment (optional) | Streamlit Community Cloud + Render | Frontend + Backend separate |

---

## 4. Development Guidelines

### Phased Implementation

| Phase | Focus | Prerequisite |
|-------|-------|--------------|
| 0 | Project setup (repo, venv, folders, deps) | — |
| 1 | Dataset study (PaySim: source, schema, target, features) | Phase 0 |
| 2 | ML pipeline (preprocess, train XGBoost, evaluate, save artifacts) | Phase 1 |
| 3 | Backend API (schemas, model loading, endpoints, validation) | Phase 2 |
| 4 | Explainability (SHAP integration) | Phase 3 |
| 5 | Frontend behavior (Streamlit flows, CSV, analytics) | Phase 3 |
| 6 | Database (SQLite, history, feedback) | Phase 3 |
| 7–9 | Integration, testing, deployment prep | Phases 3–6 |

### Working Method
1. Inspect existing project + docs first
2. One small, clearly scoped task per prompt
3. Agent explains intended file changes
4. Review against TRD/PRD
5. Run relevant tests
6. Commit working milestone
7. Update docs if design decisions change

**Do not:** Build entire app in one prompt, accept untested code, fabricate metrics.

---

## 5. Coding Standards

- **Separation of concerns:** Frontend, backend, ML, database, training — separate modules
- **Shared preprocessing:** Single implementation used by both `training/train.py` and `app/ml/preprocessing.py`
- **API contracts:** Pydantic models for all requests/responses
- **Configuration:** Thresholds, paths, limits in environment variables (`.env.example` committed, `.env` local only)
- **Type hints:** Required on all public functions
- **Error handling:** Clear 4xx for user errors, 5xx only for unexpected server failures; log server-side
- **No hardcoded predictions:** Never use fake model output; real inference only
- **Model loading:** Once at startup, not per-request
- **Explanation isolation:** SHAP failure must not break prediction response
- **Git hygiene:** No venvs, secrets, local DBs, large raw data, temp files in repo

---

## 6. Dataset & Data Processing Guidelines

### PaySim Dataset
- **Source:** Kaggle `ealaxi/paysim1` (uploader: Edgar Alonso Lopez-Rojas, PaySim author)
- **File:** `PS_20174392719_1491204439457_log.csv` (~494 MB, 6.36M rows × 11 cols)
- **License:** Academic use — verify terms manually in browser
- **Target:** `isFraud` (8,213 fraud rows = 0.1291%, imbalance ratio 773.7:1)

### Feature Contract (Finalized)
**Approved model inputs (6 features):**
- `type` — transaction type (PAYMENT, TRANSFER, CASH_OUT, DEBIT, CASH_IN)
- `amount` — transaction amount
- `oldbalanceOrg` — origin account balance before
- `newbalanceOrig` — origin account balance after
- `oldbalanceDest` — destination account balance before
- `newbalanceDest` — destination account balance after

**Excluded:**
- `nameOrig`, `nameDest` — identifiers (37% test overlap for nameDest)
- `isFlaggedFraud` — leakage (rule-derived, 0.58% coverage)
- `step` — excluded from model inputs; used ONLY for internal time-aware train/test split

### Preprocessing Rules
- Categorical encoding for `type` consistent between train/infer
- Derived features (balance diffs, etc.) must be reproducible at inference
- Time-aware split using `step` where feasible
- Fit encoders/scalers ONLY on training data — critical: no leakage
- Handle imbalance using training data only (class weights, no resampling of val/test)

---

## 7. Machine Learning Guidelines

### Model Training
- Baseline: Logistic Regression (comparison reference)
- Primary: XGBoost with class weights (`scale_pos_weight` or `class_weight`)
- Tune classification threshold on validation set — do not assume 0.5
- Evaluate on held-out test set: Precision, Recall, F1, PR-AUC, Confusion Matrix
- Save: model + preprocessor + metadata (Joblib)

### Artifacts
- `models/fraud_model.joblib` — trained XGBoost model
- `models/preprocessor.joblib` — fitted preprocessing pipeline
- `models/metadata.json` — algorithm, version, features, thresholds, split, metrics, date

### Explainability
- SHAP TreeExplainer loaded with model at startup
- Return compact explanation: top-K features with direction (increase/decrease fraud estimate)
- Feature names must match preprocessing output
- Prediction must work if SHAP fails — explanation marked unavailable, not error

---

## 8. Testing & Validation

### Test Levels
- **Unit:** preprocessing, feature engineering, scoring, validation, DB
- **API:** status codes, validation, response structure, errors
- **Integration:** API + model + DB
- **End-to-end:** Single + batch UI flows
- **ML evaluation:** Held-out test set only (precision, recall, F1, PR-AUC, confusion matrix, threshold, class counts)
- **Manual:** Usability, loading states, error clarity

### Data Leakage Checks
- `isFraud` used ONLY as target
- No post-outcome / target-derived features
- Encoders/scalers/resampling fit ONLY on training data
- No resampling of validation/test sets
- Train/inference feature order identical
- Time-aware split using `step` where feasible

### Functional Test Cases
| ID | Scenario | Expected |
|----|----------|----------|
| TC-01 | Valid single transaction | Structured prediction returned |
| TC-02 | Omit required field | Clear validation error |
| TC-03 | Text in numeric field | Validation error |
| TC-04 | Unsupported transaction type | Clear validation error |
| TC-05 | Valid CSV with required columns | Batch results returned |
| TC-06 | CSV missing required columns | Rejected, missing columns listed |
| TC-07 | Malformed/empty CSV | Clear error, app remains usable |
| TC-08 | Request transaction history | Saved records returned |
| TC-09 | Submit reviewer feedback | Feedback saved and visible |
| TC-10 | Model artifact unavailable | Backend reports not-ready |
| TC-11 | SHAP explanation fails | Prediction works, explanation unavailable |
| TC-12 | Health endpoint | API + model readiness reported |

### Exit Criteria
- All Must-priority PRD acceptance criteria pass
- Critical defects resolved
- Model metrics from held-out data
- Known limitations recorded

---

## 9. Documentation Guidelines

### Core Documents
- `docs/Overview.md` — Project summary, principles
- `docs/Requirements/PRD.md` — Product requirements, acceptance criteria
- `docs/Requirements/TRD.md` — Technical design, API, database, architecture
- `docs/Planning/Implementation_Plan.md` — Phases, tasks, completion criteria
- `docs/Implementation.md` — Coding rules, module responsibilities
- `docs/Testing.md` — Test strategy, cases, ML evaluation
- `docs/Deployment.md` — Local setup, optional cloud
- `docs/Glossary.md` — Terminology

### Data Documentation (Phase 1 Deliverables)
- `docs/DATASET.md` — Source, schema, integrity checks
- `docs/EDA_REPORT.md` — Exploratory data analysis
- `docs/FEATURE_CONTRACT.md` — Finalized feature list with exclusions

### Update Rule
Update documentation when approved design decisions change. Record dataset source, training configuration, and evaluation results for reproducibility.

---

## 10. Project Phases & Current Progress

| Phase | Status | Key Deliverables |
|-------|--------|------------------|
| 0: Project Setup | ✅ Complete | Git repo, folder structure, Conda env (Python 3.14.6), dependencies, `.gitignore`, `.env.example` |
| 1: Dataset Study | ✅ Complete | PaySim downloaded, schema inspected, target confirmed, feature contract finalized (6 features), docs created |
| 2: ML Pipeline | ✅ Complete | Preprocessing built, time-aware split, baseline + XGBoost trained, imbalance handled, threshold tuned, artifacts saved, evaluation complete |
| 3: Backend API | ✅ Complete | FastAPI app, health endpoint, Pydantic schemas, model loading at startup, single/batch predict endpoints, risk scoring, validation, error handling |
| 4: Explainability | ✅ Complete | SHAP TreeExplainer integrated, compact explanation structure, feature name verification, graceful degradation on SHAP failure |
| 5: Frontend Behavior | ⏳ Not Started | Streamlit shell, single input form, result display, CSV upload, batch table + download, summary analytics, history view, feedback UI |
| 6: Database | ✅ Complete | SQLite tables (transactions, review_feedback), SQLAlchemy models, prediction persistence, history retrieval, feedback update, DB-unavailable handling |
| 7: Integration | ⏳ Not Started | Connect Streamlit to FastAPI, test single/batch flows, invalid data handling, loading states, batch limits, response times |
| 8: Testing & Polish | ⏳ Not Started | Unit tests, API/integration tests, manual UI tests, model evaluation report, defect tracking, performance spot-checks |
| 9: Deployment & Submission | ⏳ Not Started | Local setup docs, fresh clone verification, health checks, env config, no secrets committed, limitations documented, demo screenshots |

### Cross-Cutting Concerns (Ongoing)
- Meaningful Git commits with review diffs
- No hardcoded predictions anywhere
- Type hints on all public functions
- Configurable values in `.env`, not source
- Shared preprocessing used by train + infer
- No data leakage in training pipeline
- Clear error messages for users
- Documentation updated with decisions

---

## 11. Git & Version Control Guidelines

- **Do not** run `git add`, `git commit`, or `git push` — leave all changes in working directory for manual review
- **Do not** modify Git history or remote repositories
- **Do not** stage any files
- **Commit messages:** Meaningful, review diffs before committing
- **Ignore:** Venvs, secrets, local DBs, large raw data, temp files, model artifacts (document what is committed)
- **Branch strategy:** Main branch for PRs; feature branches for development

### Files to Never Commit
- `.env` (local secrets)
- `data/raw/` (large/private data)
- `*.db`, `*.sqlite` (local database files)
- `__pycache__/`, `*.pyc`, `.pytest_cache/`
- Virtual environments
- Large model artifacts (document committed artifacts in `models/`)

---

## 12. Important Rules for AI Agents

### Must Follow
- **PRD and TRD are primary requirements** — do not deviate without reporting
- **Never invent model evaluation metrics** — use held-out test set only
- **Never use hardcoded predictions** as actual ML results
- **Keep frontend, backend, ML, database responsibilities separate**
- **Use official library documentation** when current API details are needed
- **Do not begin frontend design/implementation yet** — visual design pending

### Pending Decisions (Resolve During Implementation)
1. **Exact PaySim dataset source/version/license** — verify academic use terms
2. **Classification threshold** — tune on validation, not 0.5
3. **Risk category thresholds** — Low/Medium/High boundaries (configurable)
4. **CSV upload limits** — row count and file size for demo
5. **Model artifact structure** — versioning, metadata format
6. **SHAP explanation format** — compact structure for API response
7. **Database file path** — location for SQLite file

### Key Implementation Constraints
- Training and inference must use identical feature order and preprocessing
- Model and database failures handled with clear messages
- UI communicates with API rather than duplicating ML logic
- Tests cover preprocessing, prediction, API validation, and persistence
- Accuracy alone is insufficient — report precision, recall, F1, PR-AUC, confusion matrix
- Explanation failure must not prevent valid prediction response

---

## Quick Start (After Setup)

```bash
# 1. Clone & setup
git clone <repo>
cd ai-fraud-detection
conda create -n fraud-detection python=3.14 -y
conda activate fraud-detection
pip install --only-binary=:all: -r requirements.txt

# 2. Train model (if artifacts not present)
python training/train.py
python training/evaluate.py

# 3. Start backend
uvicorn app.backend.main:app --reload

# 4. Start frontend (separate terminal)
streamlit run app/frontend/Home.py
```