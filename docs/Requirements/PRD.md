# Product Requirements Document (PRD)

## 1. Document information
| Field | Value |
|---|---|
| Product | AI-Based Financial Fraud Detection System |
| Document | Product Requirements Document |
| Version | 1.0 |
| Status | Baseline for implementation |
| Audience | Student developer, project guide, AI coding agent |

## 2. Product vision
Build a simple web application that demonstrates how machine learning can identify potentially fraudulent transactions in simulated mobile-money data and help a reviewer understand why a transaction was flagged.

## 3. Problem and opportunity
Financial transaction datasets may contain very few fraudulent examples compared with legitimate transactions. A basic rule-only or manual process may not scale well. This prototype explores supervised machine learning, class-imbalance handling, risk scoring, and model explanations.

## 4. Target users
- **Student / project demonstrator:** enters sample transactions, uploads data, and demonstrates the system.
- **Reviewer / evaluator:** examines prediction results, explanations, history, and model evaluation.
- **Analyst role (simulated):** reviews suspicious predictions and records basic feedback.

No real banking customer or bank employee is assumed to use this academic prototype.

## 5. Goals
- Predict whether a supported transaction is likely to be fraudulent.
- Return a fraud probability and an easy-to-read risk score.
- Explain the main factors influencing a prediction.
- Support single and CSV batch analysis.
- Show basic prediction history and summary metrics.
- Demonstrate model evaluation using appropriate classification metrics.

## 6. Non-goals and exclusions
- No live bank, payment gateway, UPI, or financial institution integration.
- No real customer data or real account authentication.
- No automatic transaction blocking, reversal, or fund movement.
- No claim that a prediction proves criminal activity.
- No complex multi-user roles, enterprise access control, or production monitoring.
- No mobile application.
- No real-time streaming pipeline.
- No guarantee of production-grade fraud detection accuracy.

## 7. User journeys

### 7.1 Analyze one transaction
1. User opens the application.
2. User enters the supported transaction fields.
3. User submits the transaction.
4. The application validates the values.
5. The backend returns a prediction, probability, risk score, and explanation.
6. The result is displayed and may be saved to history.

### 7.2 Analyze a CSV file
1. User uploads a CSV containing supported transaction columns.
2. The application checks required columns and data types.
3. Valid rows are processed by the backend in a batch.
4. Results are returned with a prediction and risk score for each row.
5. User views a summary and may download the results as CSV.

### 7.3 Review a prediction
1. User opens transaction history.
2. User selects a record.
3. User marks it as reviewed and may provide a simple feedback label.
4. Feedback is stored for demonstration and analysis; it does not automatically retrain the model.

## 8. Functional requirements
| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Accept a single transaction through a form. | Must |
| FR-02 | Validate required fields, numeric values, and supported transaction types. | Must |
| FR-03 | Return a fraud / non-fraud prediction. | Must |
| FR-04 | Return fraud probability and a 0–100 risk score. | Must |
| FR-05 | Show a concise explanation of influential features using SHAP. | Should |
| FR-06 | Accept a CSV file for batch prediction. | Must |
| FR-07 | Reject or report invalid CSV columns and invalid rows clearly. | Must |
| FR-08 | Allow the user to download batch results as CSV. | Should |
| FR-09 | Store prediction history in SQLite. | Should |
| FR-10 | Show basic counts and prediction summaries. | Should |
| FR-11 | Allow basic reviewer feedback on a stored prediction. | Could |
| FR-12 | Show model evaluation results such as precision, recall, F1, PR-AUC, and confusion matrix. | Must |

## 9. Input data requirements
The initial transaction form should support the following PaySim-style fields:
- `type` — transaction type (for example, PAYMENT, TRANSFER, CASH_OUT, DEBIT, CASH_IN).
- `amount` — transaction amount.
- `oldbalanceOrg` — origin account balance before the transaction.
- `newbalanceOrig` — origin account balance after the transaction.
- `oldbalanceDest` — destination account balance before the transaction.
- `newbalanceDest` — destination account balance after the transaction.

The backend may derive additional features from these values if the training pipeline uses the same feature engineering. Dataset-specific columns such as `step` may be required by the final model pipeline; the final form and API schema must match the trained model's feature contract. Do not invent default values silently.

## 10. Output requirements
For each accepted transaction, return:
- Prediction label: `FRAUD` or `NOT_FRAUD`.
- Fraud probability, expressed as a percentage.
- Risk score from 0 to 100.
- Risk category, such as Low / Medium / High, based on documented configurable thresholds.
- Short explanation of influential features when SHAP output is available.
- A prediction identifier when the result is saved.

The probability and risk score are model estimates, not certainty. Risk category thresholds must be selected and documented during validation rather than presented as universal standards.

## 11. Non-functional requirements
- **Usability:** forms, errors, and results should be understandable to a first-time demonstrator.
- **Performance:** common single predictions should feel responsive; avoid unnecessary model reloads and repeated preprocessing.
- **Reliability:** invalid inputs should return clear errors rather than crash the application.
- **Maintainability:** separate UI, API, preprocessing, model, and database code.
- **Reproducibility:** record dataset source, training configuration, and evaluation results.
- **Privacy:** use simulated/public data only; do not request real personal or banking credentials.
- **Portability:** provide clear local setup instructions.

## 12. Acceptance criteria
- A valid single transaction returns a structured prediction response.
- Invalid or missing fields produce a clear validation error.
- A valid CSV can be analyzed and results can be downloaded.
- An invalid CSV is rejected with an actionable message.
- The prediction result includes label, probability, and risk score.
- SHAP explanation is displayed when explanation generation succeeds; failures do not break the prediction.
- Prediction history is saved and can be viewed when persistence is enabled.
- Evaluation metrics are generated from a held-out test set and documented.
- The application can be started locally using the documented commands.

## 13. Assumptions and dependencies
- PaySim simulated mobile-money data is the initial dataset candidate.
- Dataset access, license/terms, and exact column availability must be checked before training.
- The dataset's `isFraud` column is the target label and must never be used as a prediction feature.
- The final model feature list will be fixed and shared by training and inference.
- Python 3.14 and the selected libraries are available in the development environment.
- UI visual direction will be supplied separately; this document defines behavior, not final styling.

## 14. Risks
- Severe class imbalance may produce misleading accuracy.
- Synthetic data may not represent real-world fraud patterns.
- Incorrect feature alignment between training and inference can invalidate predictions.
- SHAP explanations can be misunderstood as proof of fraud.
- Large CSV uploads may affect response time and memory.

## 15. Success measures
- All Must-priority functional requirements pass their acceptance checks.
- Model performance is reported using precision, recall, F1, PR-AUC, and confusion matrix, not accuracy alone.
- The complete demo flow works locally.
- Limitations and dataset assumptions are clearly explained in the project report.
