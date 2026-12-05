# CLAUDE.md — AI-Based Financial Fraud Detection System

> Project configuration for AI agents. Read this before making changes.

---

## Project Overview

**AI-Based Financial Fraud Detection System** — College-level academic prototype that analyzes simulated financial transactions (PaySim mobile-money data) and estimates fraud probability with risk scoring and SHAP explanations.

- **Type:** Web application (Streamlit frontend + FastAPI backend)
- **Status:** Documentation baseline — implementation not started
- **Scope:** Educational decision-support prototype using simulated data only
- **Non-goals:** No live banking integration, no real customer data, no automatic transaction blocking, no production-grade guarantees

---

## Technology Stack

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

## Architecture Overview

**Layered architecture** (TRD §3):

```
Presentation Layer     →  Streamlit pages, forms, tables, charts
API Layer              →  FastAPI routes, request/response schemas
Service Layer          →  Validation, preprocessing, prediction, risk scoring, explanation
ML Layer               →  Trained XGBoost model + feature pipeline
Persistence Layer      →  SQLite repository (transactions, review_feedback)
Training Layer         →  Offline scripts (train.py, evaluate.py)
```

**Runtime data flow** (TRD §4):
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

## Project Directory Structure

```
ai-fraud-detection/
├── app/
│   ├── frontend/
│   │   ├── Home.py                 # Streamlit entry point
│   │   └── pages/                  # Streamlit multipage routes
│   ├── backend/
│   │   ├── main.py                 # FastAPI app factory
│   │   ├── api/                    # Route definitions
│   │   ├── schemas/                # Pydantic request/response models
│   │   ├── services/               # Business logic: prediction, scoring, persistence
│   │   └── database/               # SQLite connection, repositories
│   └── ml/
│       ├── preprocessing.py        # Shared feature engineering (train + inference)
│       ├── predict.py              # Model loading + inference
│       └── explain.py              # SHAP explanation generation
├── data/
│   ├── raw/                        # Local only; do not commit large/private data
│   └── processed/                  # Cleaned/transformed datasets
├── models/                         # Saved model artifacts (versioned)
├── training/
│   ├── train.py                    # Training pipeline
│   └── evaluate.py                 # Held-out evaluation + metrics export
├── tests/
│   ├── unit/                       # Preprocessing, validation, scoring, DB
│   ├── integration/                # API + model + DB
│   └── sample_data/                # Synthetic fixtures for repeatable tests
├── docs/                           # Additional documentation
├── .env.example                    # Non-secret defaults
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Coding Conventions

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

## Development Workflow

**Phased implementation** (Implementation_Plan.md):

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

**Working method (vibe coding):**
1. Inspect existing project + docs first
2. One small, clearly scoped task per prompt
3. Agent explains intended file changes
4. Review against TRD/PRD
5. Run relevant tests
6. Commit working milestone
7. Update docs if design decisions change

**Do not:** Build entire app in one prompt, accept untested code, fabricate metrics.

---

## Testing Requirements

**Levels** (Testing.md §2):
- Unit: preprocessing, feature engineering, scoring, validation, DB
- API: status codes, validation, response structure, errors
- Integration: API + model + DB
- End-to-end: Single + batch UI flows
- ML evaluation: Held-out test set only (precision, recall, F1, PR-AUC, confusion matrix, threshold, class counts)
- Manual: Usability, loading states, error clarity

**Data leakage checks** (Testing.md §5):
- `isFraud` used ONLY as target
- No post-outcome / target-derived features
- Encoders/scalers/resampling fit ONLY on training data
- No resampling of validation/test sets
- Train/inference feature order identical
- Time-aware split using `step` where feasible

**Exit criteria** (Testing.md §10):
- All Must-priority PRD acceptance criteria pass
- Critical defects resolved
- Model metrics from held-out data
- Known limitations recorded

---

## Important Restrictions & Instructions for AI Agents

### Must Follow
- **PRD and TRD are primary requirements** — do not deviate without reporting
- **Never invent model evaluation metrics** — use held-out test set only
- **Never use hardcoded predictions** as actual ML results
- **Keep frontend, backend, ML, database responsibilities separate**
- **Use Context7** when current library documentation is needed
- **Use connected MCP tools/skills** only when relevant
- **Do not begin frontend design/implementation yet** — visual design pending

### Pending Decisions (Resolve During Implementation)
1. **Exact PaySim dataset source/version/license** — verify academic use terms
2. **Feature contract** — whether `step` column is required; final feature list
3. **Classification threshold** — tune on validation, not 0.5
4. **Risk category thresholds** — Low/Medium/High boundaries (configurable)
5. **CSV upload limits** — row count and file size for demo
6. **Model artifact structure** — versioning, metadata format
7. **SHAP explanation format** — compact structure for API response
8. **Database file path** — location for SQLite file

### Documentation References
- `Documentation/Requirements/PRD.md` — Product requirements, acceptance criteria
- `Documentation/Requirements/TRD.md` — Technical design, API, database, architecture
- `Documentation/Planning/Implementation_Plan.md` — Phases, tasks, completion criteria
- `Documentation/Implementation.md` — Coding rules, module responsibilities
- `Documentation/Testing.md` — Test strategy, cases, ML evaluation
- `Documentation/Deployment.md` — Local setup, optional cloud
- `Documentation/Glossary.md` — Terminology
- `Documentation/Overview.md` — Project summary, principles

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

---

*Generated from project documentation. Update when approved design decisions change.*