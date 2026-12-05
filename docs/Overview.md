# Project Overview

## 1. Project summary
The AI-Based Financial Fraud Detection System is a web-based academic prototype that analyzes simulated financial transactions and estimates whether a transaction is likely to be fraudulent. It uses a machine-learning classifier and provides a risk score and an explanation of influential input features.

## 2. Problem statement
Manual review of large numbers of transactions can be slow and inconsistent. This project demonstrates how a machine-learning model can help identify suspicious transactions and prioritize them for human review.

## 3. Proposed solution
A user enters one transaction or uploads a CSV file. The Streamlit interface sends the data to a FastAPI backend. The backend validates and preprocesses the input, runs the trained XGBoost model, calculates a risk score, generates an explanation where available, and returns the result. Transaction results can be stored in SQLite for history and simple review.

## 4. Main capabilities
1. Single-transaction fraud prediction.
2. CSV-based batch prediction.
3. Fraud probability and 0–100 risk score.
4. Human-readable explanation using SHAP.
5. Transaction history.
6. Basic reviewer feedback (for example, mark a prediction as reviewed or incorrect).
7. Summary analytics for the analyzed transactions.

## 5. High-level workflow
`User → Streamlit UI → FastAPI → Validation & preprocessing → XGBoost model → Risk score + SHAP explanation → SQLite (where applicable) → Result shown to user`

## 6. Development lifecycle
1. Define requirements (PRD).
2. Define technical design (TRD).
3. Break work into implementation tasks.
4. Build and integrate the application.
5. Test functionality and model quality.
6. Prepare local demonstration and optional cloud deployment.

## 7. Project principles
- Keep the implementation appropriate for a college project.
- Prefer clear, maintainable code over unnecessary complexity.
- Keep model training separate from application inference.
- Validate all user-provided data.
- Make the system fast and responsive for normal demo-sized inputs.
- Treat predictions as decision support, not proof of fraud.
- UI visual design will be finalized separately before frontend styling is implemented.
