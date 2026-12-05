# Implementation Guide

## 1. Purpose
This document gives practical coding rules for implementing the approved design. It is not a record of completed work. Update the status as development progresses.

## 2. Implementation rules
- Keep frontend, backend, ML, database, and training responsibilities separate.
- Keep model training offline and inference inside the backend service.
- Use one shared preprocessing/feature-building implementation for training and inference.
- Define API contracts with Pydantic models.
- Keep thresholds and paths configurable.
- Use type hints and clear function names.
- Add concise comments for non-obvious logic; avoid excessive comments.
- Log useful technical errors without exposing sensitive values.
- Do not hardcode prediction examples as actual model output.

## 3. Suggested module responsibilities
| Module | Responsibility |
|---|---|
| `training/train.py` | Load prepared data, train model, save artifacts |
| `training/evaluate.py` | Evaluate held-out data and save metrics |
| `app/ml/preprocessing.py` | Validate and transform raw features consistently |
| `app/ml/predict.py` | Load model and return probabilities/predictions |
| `app/ml/explain.py` | Generate SHAP explanations |
| `app/backend/api/` | Define API routes |
| `app/backend/schemas/` | Define request and response models |
| `app/backend/services/` | Orchestrate validation, prediction, scoring, and persistence |
| `app/backend/database/` | SQLite connection and repository functions |
| `app/frontend/` | Streamlit pages and API client |
| `tests/` | Automated unit and integration tests |

## 4. Model artifact contract
Store the trained model and any required preprocessing/metadata artifacts together or in a clearly versioned structure. Record:
- Model algorithm and library version.
- Training dataset source and selected features.
- Feature order and categorical encoding.
- Decision threshold and risk-category thresholds.
- Training/validation/test split method.
- Evaluation metrics and training date.

The backend must fail with a clear startup error if required model artifacts are missing or incompatible.

## 5. Feature contract
The training and inference paths must use exactly the same feature names, types, order, and transformations. The API should reject missing required values. Do not silently substitute zero for missing balances or missing transaction attributes unless that behavior is explicitly justified and documented.

## 6. Risk scoring
A simple initial approach is `risk_score = round(fraud_probability * 100)`. Risk categories should use configurable ranges selected during validation. The classification label should use the validation-selected threshold, which may differ from the score display boundaries. Document both separately.

## 7. Error handling
Expected user errors include missing fields, unsupported transaction type, negative amount where disallowed, malformed CSV, missing CSV columns, and oversized uploads. Return concise, actionable messages. Unexpected errors should be logged server-side and return a generic message to the client.

## 8. Git and repository hygiene
- Use meaningful commits.
- Do not commit virtual environments, secrets, local databases, large raw datasets, or temporary files.
- Keep `.env.example` free of real credentials.
- Add generated model files to Git only if their size and dataset terms permit it.
- Review `git diff` before committing AI-generated changes.

## 9. Implementation status
Set each phase in `Planning/Implementation_Plan.md` to Not Started, In Progress, Blocked, or Done. Record actual decisions and results; never mark work complete based only on generated code.
