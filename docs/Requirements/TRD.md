# Technical Requirements Document (TRD)

## 1. Document information
| Field | Value |
|---|---|
| Product | AI-Based Financial Fraud Detection System |
| Document | Technical Requirements Document |
| Version | 1.0 |
| Status | Baseline for implementation |

## 2. Technology stack
| Layer | Technology | Purpose |
|---|---|---|
| Development environment | Google Antigravity | AI-assisted coding and project work |
| Language | Python 3.14 | Application and ML code |
| Frontend | Streamlit + custom CSS | Web interface |
| Backend | FastAPI + Uvicorn | Validation and prediction API |
| Data handling | Pandas, NumPy | Cleaning and transformation |
| ML | scikit-learn, XGBoost, imbalanced-learn | Training and evaluation |
| Explainability | SHAP | Feature contribution explanations |
| Database | SQLite | Prediction history and feedback |
| Visualization | Plotly | Charts and summaries |
| Model persistence | Joblib | Save and load trained artifacts |
| Testing | Pytest, Postman | Automated tests and manual API checks |
| Version control | Git, GitHub | Source history and collaboration |
| Deployment (optional) | Streamlit Community Cloud + Render | Hosted demo |

## 3. Architecture
Use a simple layered architecture:
- **Presentation layer:** Streamlit pages, forms, tables, charts, and user feedback.
- **API layer:** FastAPI routes and request/response schemas.
- **Service layer:** validation, preprocessing, prediction, risk scoring, and explanation logic.
- **ML layer:** trained XGBoost model and its feature-preparation pipeline.
- **Persistence layer:** SQLite repository for prediction records and feedback.
- **Training layer:** offline scripts/notebooks for data preparation, training, and evaluation.

The model is trained offline. The application loads the saved model once during backend startup and uses it for inference.

## 4. Runtime data flow
1. User enters a transaction in Streamlit or uploads a CSV.
2. Streamlit sends the data to the FastAPI endpoint.
3. FastAPI validates the request schema.
4. The service applies the same feature transformations used during training.
5. The model returns a fraud probability.
6. The service converts the probability to a label and 0–100 risk score using documented thresholds.
7. SHAP generates a concise explanation where supported.
8. The service stores the result in SQLite when history is enabled.
9. FastAPI returns structured JSON and Streamlit displays it.

## 5. Model development requirements
### 5.1 Dataset
Use PaySim simulated mobile-money transaction data as the initial candidate. Verify the downloaded dataset's source, terms, columns, and integrity before use.

### 5.2 Target and features
- Target: `isFraud`.
- Candidate raw fields: `type`, `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest`; include `step` only if it is part of the finalized feature contract.
- Exclude identifiers such as `nameOrig` and `nameDest` from model features unless a documented experiment justifies otherwise.
- Never include `isFraud` or post-outcome labels in input features.
- Create derived balance-difference or consistency features only if they can be reproduced identically at inference time.

### 5.3 Training and validation
- Inspect missing values, invalid values, duplicates, class distribution, and feature ranges.
- Encode categorical transaction type consistently.
- Use a time-aware split based on `step` where feasible to reduce temporal leakage; document the chosen split.
- Fit preprocessing only on training data.
- Address class imbalance using class weights or a training-only resampling method. Never resample the validation/test sets.
- Tune the classification threshold on validation data; do not assume 0.5 is optimal.
- Evaluate on untouched test data.

### 5.4 Metrics
Report confusion matrix, precision, recall, F1-score, and PR-AUC. Accuracy may be included only as a secondary metric because the target is highly imbalanced. Record the threshold and test-set composition.

### 5.5 Explainability
Use SHAP with the trained model to identify features that influenced an individual prediction. Present the explanation as model behavior, not causal proof. Explanation failure must not prevent a valid prediction response.

## 6. API design
Base path: `/api/v1`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check API and model readiness |
| POST | `/predict` | Predict one transaction |
| POST | `/predict/batch` | Predict a list of transactions |
| GET | `/transactions` | List saved prediction history |
| GET | `/transactions/{id}` | Get one saved prediction |
| PATCH | `/transactions/{id}/feedback` | Save reviewer feedback |
| GET | `/model/metrics` | Return stored evaluation summary |

### 6.1 Single prediction request example
```json
{
  "type": "TRANSFER",
  "amount": 50000,
  "oldbalanceOrg": 5,
  "newbalanceOrig": 50000,
  "oldbalanceDest": 10000,
  "newbalanceDest": 60000
}
```
This is an illustrative request only. The final schema must include every feature required by the trained pipeline. In particular, include `step` if the finalized model requires it; do not fabricate it silently.

### 6.2 Response example
```json
{
  "prediction_id": 1,
  "prediction": "FRAUD",
  "fraud_probability": 0.91,
  "risk_score": 91,
  "risk_category": "HIGH",
  "explanation": [
    {"feature": "amount", "impact": "increased fraud estimate"}
  ]
}
```
Values are illustrative and must not be hardcoded. The explanation structure may be simplified during implementation.

### 6.3 API behavior
- Use Pydantic request and response models.
- Return HTTP 422 for schema/type validation errors.
- Return clear 4xx errors for unsupported file/data formats and 5xx errors only for unexpected server failures.
- Set a reasonable CSV row/file-size limit for the demo and document it.
- Do not expose local filesystem paths, stack traces, or secrets in API responses.

## 7. Database design
SQLite is sufficient for this academic prototype.

### `transactions`
- `id` — integer primary key
- `created_at` — timestamp
- `transaction_type` — text
- `amount` — real
- `input_data` — JSON text containing the supported input fields
- `prediction` — text
- `fraud_probability` — real
- `risk_score` — integer
- `risk_category` — text
- `explanation` — JSON text, nullable

### `review_feedback`
- `id` — integer primary key
- `transaction_id` — foreign key to `transactions.id`
- `feedback_label` — text
- `review_note` — text, nullable
- `reviewed_at` — timestamp

Keep the schema small. Do not store credentials, payment details, or unnecessary personal information.

## 8. Suggested project structure
```text
ai-fraud-detection/
├── app/
│   ├── frontend/
│   │   ├── Home.py
│   │   └── pages/
│   ├── backend/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── database/
│   └── ml/
│       ├── preprocessing.py
│       ├── predict.py
│       └── explain.py
├── data/
│   ├── raw/              # local only; do not commit large/private data
│   └── processed/
├── models/               # saved model artifacts; document what is committed
├── training/
│   ├── train.py
│   └── evaluate.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── sample_data/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 9. Performance and reliability
- Load the model and explainer once where practical, not for every request.
- Avoid repeated preprocessing and unnecessary disk access.
- Process batch inputs in bounded chunks if needed.
- Return clear errors for invalid input.
- Keep prediction and explanation paths separable so explanation issues do not take down inference.
- Set sensible request and upload limits.

## 10. Security and privacy
- Use only simulated/public dataset records in the demo.
- Do not collect real bank credentials, card numbers, OTPs, or personal identifiers.
- Validate and constrain all incoming values and uploaded files.
- Keep secrets in environment variables; commit only `.env.example`.
- Ignore local datasets, database files, logs, and sensitive artifacts where appropriate.
- Do not expose database files or model internals through public static paths.

## 11. Configuration
Keep configurable values outside source code where appropriate:
- API base URL for frontend.
- Database path.
- Model artifact path.
- Prediction threshold and risk-category thresholds.
- Batch upload size/row limit.
- Logging level.

## 12. Technical acceptance criteria
- Backend starts and `/health` reports readiness.
- Training and inference use the same feature order and preprocessing.
- Single and batch prediction endpoints return the documented schema.
- Model and database failures are handled with clear messages.
- UI communicates with the API rather than duplicating ML logic.
- Tests cover preprocessing, prediction, API validation, and persistence.
