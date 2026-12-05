# Testing Strategy

## 1. Objective
Verify that the application accepts valid transactions, rejects invalid data, returns consistent model results, and supports the main user journeys. Evaluate model quality separately from software correctness.

## 2. Test levels
- **Unit tests:** preprocessing, feature engineering, scoring, validation helpers, and database functions.
- **API tests:** endpoint status codes, request validation, response structure, and error handling.
- **Integration tests:** API + model + database interactions.
- **End-to-end tests:** single transaction and CSV batch flows through the UI.
- **ML evaluation:** held-out model performance and threshold behavior.
- **Manual checks:** usability, loading behavior, and clear error messages.

## 3. Functional test cases
| ID | Scenario | Expected result |
|---|---|---|
| TC-01 | Submit a valid supported transaction | Structured prediction is returned. |
| TC-02 | Omit a required field | Request is rejected with a clear validation message. |
| TC-03 | Send text in a numeric field | Validation error; API remains available. |
| TC-04 | Send an unsupported transaction type | Clear validation error. |
| TC-05 | Submit a valid CSV with required columns | Batch results are returned. |
| TC-06 | Upload CSV missing required columns | Upload is rejected and missing columns are listed. |
| TC-07 | Upload malformed or empty CSV | Clear error; application remains usable. |
| TC-08 | Request transaction history | Saved records are returned. |
| TC-09 | Submit reviewer feedback for an existing record | Feedback is saved and visible. |
| TC-10 | Model artifact is unavailable | Backend reports not-ready state or clear startup failure. |
| TC-11 | SHAP explanation fails | Prediction remains available with explanation marked unavailable. |
| TC-12 | Call health endpoint | API and model readiness are reported accurately. |

## 4. ML evaluation
Evaluate only on a held-out test set that was not used for training or threshold selection. Record:
- Confusion matrix.
- Precision.
- Recall.
- F1-score.
- PR-AUC.
- Decision threshold.
- Number of fraud and non-fraud records in the test set.

Accuracy alone is insufficient for a highly imbalanced dataset. Compare the model with a simple baseline where practical. Do not claim a model is good based only on training performance.

## 5. Data and leakage checks
- Confirm `isFraud` is used only as the target.
- Exclude post-outcome labels and target-derived columns from features.
- Fit encoders, scalers, and resampling only on training data.
- Do not resample validation or test data.
- Confirm train and inference feature order is identical.
- Prefer a time-aware split where feasible and document limitations.

## 6. Performance checks
For the college demonstration:
- Confirm a single prediction returns without unnecessary delay.
- Confirm model artifacts are not reloaded for every request.
- Test a representative CSV within the documented upload limit.
- Confirm the UI shows a loading state during longer operations.
- Record observed timings on the development machine; do not invent performance claims.

## 7. Test environment and tools
- Pytest for automated tests.
- FastAPI TestClient for API tests.
- Postman for manual endpoint checks.
- A small synthetic test fixture for repeatable software tests.
- A held-out PaySim test set for model evaluation.

## 8. Test execution checklist
- [ ] Install dependencies in a clean virtual environment.
- [ ] Run unit tests.
- [ ] Run API tests.
- [ ] Run integration tests.
- [ ] Perform single-transaction UI test.
- [ ] Perform valid and invalid CSV tests.
- [ ] Verify history and feedback.
- [ ] Generate and review model evaluation metrics.
- [ ] Record defects and retest fixes.

## 9. Test report template
| Field | Result |
|---|---|
| Test date | To be filled |
| Application version / commit | To be filled |
| Python and dependency versions | To be filled |
| Unit test result | To be filled |
| API / integration result | To be filled |
| End-to-end result | To be filled |
| Model metrics | To be filled |
| Known issues | To be filled |
| Tested by | To be filled |

## 10. Exit criteria
All Must-priority PRD acceptance criteria pass, critical defects are resolved, model metrics are generated from held-out data, and known limitations are recorded.
