# Implementation Plan

## 1. Objective
Build the academic fraud-detection prototype in small, verifiable phases. Use Antigravity for AI-assisted coding, but review generated code, run tests, and understand each module before accepting it.

## 2. Development phases

| Phase | Tasks | Deliverable | Completion criteria |
|---|---|---|---|
| 0. Project setup | Create repository, folders, virtual environment, dependency file, `.gitignore`, and documentation. | Clean project skeleton | App environment installs and Git is initialized. |
| 1. Dataset study | Obtain PaySim data, inspect columns, target distribution, missing values, and data types. | Data understanding report | Dataset source and selected feature list are documented. |
| 2. ML pipeline | Preprocess data, encode transaction type, engineer reproducible features, train XGBoost, evaluate, and save artifacts. | Trained model and metrics | Held-out evaluation is complete and model loads successfully. |
| 3. Backend API | Build Pydantic schemas, model-loading service, prediction service, risk scoring, health and prediction endpoints. | FastAPI service | Valid and invalid API requests behave as expected. |
| 4. Explainability | Integrate SHAP and create concise per-transaction explanations. | Explanation service | Explanation is returned where available without breaking predictions. |
| 5. Frontend behavior | Build Streamlit navigation, single-input flow, result view, CSV upload, and analytics. | Functional frontend | Main user journeys work against the API. Visual styling is a separate design step. |
| 6. Database | Add SQLite persistence, history view, and basic reviewer feedback. | History and feedback | Saved records can be listed and feedback can be updated. |
| 7. Integration | Connect all modules, handle errors, add loading states, and verify batch flow. | Integrated application | End-to-end demo works locally. |
| 8. Testing and polish | Run unit, integration, and manual tests; fix defects; check responsiveness and performance. | Test report | Must-have acceptance criteria pass. |
| 9. Deployment and submission | Prepare run instructions, optional cloud deployment, screenshots, report evidence, and final demo dataset. | Submission-ready project | Fresh setup and demo steps are documented. |

## 3. Task breakdown

### Phase 0 — Setup
- [ ] Create Git repository.
- [ ] Create the proposed folder structure.
- [x] Create and activate Python 3.14 virtual environment (`fraud-detection` Conda env).
- [ ] Add dependencies and `.gitignore`.
- [ ] Confirm FastAPI and Streamlit can run independently.

### Phase 1 — Dataset
- [ ] Download the chosen PaySim dataset from a source whose terms permit academic use.
- [ ] Record source, file name, and dataset version/date.
- [ ] Inspect schema, target distribution, missing values, and duplicates.
- [ ] Confirm the target is `isFraud`.
- [ ] Finalize model input features and document exclusions.

### Phase 2 — Model
- [x] Build reusable preprocessing code.
- [x] Split data appropriately; prefer a time-aware split using `step` where feasible.
- [x] Train a baseline model and XGBoost model.
- [x] Handle imbalance using training data only.
- [x] Evaluate precision, recall, F1, PR-AUC, and confusion matrix.
- [x] Choose and record a validation-based decision threshold.
- [x] Save model and preprocessing artifacts with Joblib.

### Phase 3 — API
- [x] Create FastAPI app and health endpoint.
- [x] Define request/response schemas.
- [x] Load model artifacts at startup.
- [x] Implement single prediction endpoint.
- [x] Implement batch prediction endpoint.
- [x] Implement risk score and category mapping.
- [x] Add validation and exception handling.

### Phase 4 — Explainability
- [x] Add SHAP explanation service.
- [x] Return top contributing features in a compact structure.
- [x] Verify explanation direction and feature names.
- [x] Ensure prediction still works if explanation fails.

### Phase 5 — Frontend
- [ ] Create Streamlit application shell and navigation.
- [ ] Add single transaction input.
- [ ] Add result display for label, probability, score, and explanation.
- [ ] Add CSV upload, validation feedback, results table, and download.
- [ ] Add summary analytics.
- [ ] Apply the visual design after the user provides UI direction.

### Phase 6 — Database
- [x] Create SQLite tables.
- [x] Save prediction records.
- [x] Add transaction history retrieval.
- [x] Add basic reviewer feedback update.
- [x] Handle database-unavailable errors safely.

### Phase 7–9 — Integration, validation, release
- [ ] Connect Streamlit to FastAPI.
- [ ] Test complete single and batch journeys.
- [ ] Test invalid data and failure states.
- [ ] Check common response times and batch limits.
- [ ] Prepare local setup and launch instructions.
- [ ] Optionally deploy frontend and backend separately.
- [ ] Capture screenshots and evaluation evidence for college submission.

## 4. Dependency order
Dataset understanding must precede model training. The finalized feature contract must precede API schema finalization. The API should be testable before connecting the frontend. Database history and feedback can be integrated after the basic prediction flow works.

## 5. Working method for vibe coding
For each task:
1. Ask the coding agent to inspect the existing project and relevant documentation first.
2. Give it one small, clearly scoped task.
3. Ask it to explain the files it intends to change.
4. Review the generated code and confirm it follows the TRD.
5. Run the relevant tests and inspect the output.
6. Commit a working milestone to Git.
7. Update documentation if an approved design decision changes.

Do not ask the agent to build the entire application in one prompt. Do not accept untested code or fabricated model metrics.

## 6. Definition of done
A task is complete when its code is integrated, relevant tests pass, errors are handled, documentation is updated where needed, and the change is committed. The overall project is complete when the PRD acceptance criteria are met and the final test/evaluation results are recorded.
