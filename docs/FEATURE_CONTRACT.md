# Feature Contract — PaySim Fraud Detection

> Status: **APPROVED — Phase 1 decisions finalized.** This is the single source of truth for model input features. Training (`training/train.py`) and inference (`app/ml/preprocessing.py`) must both read this exact contract.

## 1. Contract summary

- **Target:** `isFraud` (1 = fraud). Used ONLY as target — never an input feature.
- **Model input features (exact order):**

| # | Feature | Dtype at inference |
|---|---|---|
| 1 | `type` | categorical: CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER |
| 2 | `amount` | float ≥ 0 |
| 3 | `oldbalanceOrg` | float ≥ 0 |
| 4 | `newbalanceOrig` | float ≥ 0 |
| 5 | `oldbalanceDest` | float ≥ 0 |
| 6 | `newbalanceDest` | float ≥ 0 |

**Encoding:** `type` → one-hot (5 columns, drop none, fixed column order alphabetical: CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER). This is fixed and shared by training + inference. The one-hot type columns form the exact feature vector order: `type_CASH_IN`, `type_CASH_OUT`, `type_DEBIT`, `type_PAYMENT`, `type_TRANSFER`, `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest` (total 10 features).

**Missing values:** PaySim has none; at inference, missing any required field is a **validation error (4xx)**, never a silent default. No imputation is defined — do not invent values.

**Derived features:** none in v1. Balance-difference features (e.g., `amount - oldbalanceOrg`) were evaluated in EDA and are *not* added now to avoid unnecessary feature engineering (TRD §5.2 permits them later only if reproducible at inference). The raw balances already carry the strong signal (`oldbalanceOrg ≈ amount` in 97.8% of fraud).

## 2. Per-feature specification

| Feature | Required | Validation rules | Include? | Reason |
|---|---|---|---|---|
| `type` | Required | one of the 5 known values; unknown value → 4xx | **YES** | Necessary condition: 100% of fraud is TRANSFER/CASH_OUT. |
| `amount` | Required | float ≥ 0; 0 allowed (16 legit-in-data fraud rows use 0) | **YES** | Strongest amount-based signal; fraud median 5.9× overall. |
| `oldbalanceOrg` | Required | float ≥ 0 | **YES** | Pre-transaction origin balance. Key discriminator (fraud drains origin: `oldbalanceOrg ≈ amount` in 97.8% of fraud vs ~0% non-fraud). |
| `newbalanceOrig` | Required | float ≥ 0 | **YES** | Post-transaction origin balance (see §6 caveat). `== 0` in 98% of fraud. |
| `oldbalanceDest` | Required | float ≥ 0 | **YES** | Pre-transaction destination balance. Distinguishes merchant-destined (always 0) from account-destined transfers. |
| `newbalanceDest` | Required | float ≥ 0 | **YES** | Post-transaction destination balance (see §6 caveat). Destination unchanged despite nonzero amount in 49.6% of fraud vs 0.06% non-fraud. |
| `nameOrig` | — | not accepted as model input | **NO** | 6,353,307 unique of 6,362,620 rows (max repeat 3). Effectively a row ID; zero generalizable signal; test overlap 0.23%. |
| `nameDest` | — | not accepted as model input | **NO** | 2.72M uniques; the only recurring pattern is the merchant `M` prefix, which is fully determined by `type == PAYMENT` (already captured by `type`). 37.19% test overlap would invite memorization, not learning. |
| `isFlaggedFraud` | — | not accepted as model input | **NO** | **Leakage.** It is a rule (`type == TRANSFER and amount > 200,000`) built from the same fields we already have, and it fires on only 16/2,740 qualifying transfers (0.58%), all fraud — including it would teach the model "flagged ⇒ fraud" with near-zero coverage and rule-derived circularity. |
| `isFraud` | — | target only | — | Target. Never an input. |
| `step` | — | not accepted as model input | **NO** | Simulated time step (1–743) not a real-world timestamp; weak per-row predictive power; excluded to avoid fabricating inference-time acquisition. Time-aware split uses `step` internally during training only. |

## 3. Feature order & train/inference consistency

1. `training/train.py` and `app/ml/preprocessing.py` must share ONE implementation (project rule: shared preprocessing).
2. Column order in the final model matrix: `type_*` one-hot (alphabetical), `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest` — the 10 columns of §1. Any scaler is fit on training data only.
3. A metadata file (`models/metadata.json`, Phase 2) will record the exact feature list + order at training time; the API validates incoming requests against it.

## 4. How each input channel obtains the features

| Channel | `type` | `amount` | balances |
|---|---|---|---|
| Manual form (Streamlit) | Dropdown of the 5 types | Number input | 4 number inputs |
| API `POST /predict` | Required enum | Required float | Required floats |
| CSV batch upload | `type` column required | required | 4 required columns |

`step` is not collected by any channel — it is not a model input (§2); the time-aware split uses it internally during training only (§7). CSV rows missing any required column → rejected with row-level error listing the missing/invalid columns (Testing.md requirement). No fabricated defaults for any field, per project rules.

## 5. Target & evaluation-only fields

- `isFraud`: present only in the training CSV; never accepted by API schemas.
- `isFlaggedFraud`: **excluded entirely** (§2). It will not appear in any API schema, CSV template, or preprocessing output. Kept in the raw dataset for documentation only.

## 6. Post-transaction analysis vs pre-transaction prevention (important)

**This system performs POST-transaction analysis, not pre-transaction prevention.**

`newbalanceOrig` and `newbalanceDest` are balances **after** the transaction completed. Including them means the model answers: *"given this transaction has executed and we can see both sides' balances before and after, is it likely fraudulent?"*

Consequences that follow from this choice (must be stated in the report/README):

1. **Not a blocking system.** By the time post-transaction balances exist, the money has moved. The output is for review, triage, and decision support — consistent with the PRD's non-goal of "no automatic transaction blocking."
2. **Alternative was considered and rejected for v1:** dropping `newbalance*` to make a pre-transaction model. EDA shows that would discard the two strongest balance signals (`newbalanceOrig == 0` in 98% of fraud; destination-unchanged in 49.6% of fraud) and materially reduce detection quality. A pre-transaction variant can be a future experiment.
3. **Framing:** all UI copy must describe results as post-transaction risk analysis for reviewer triage — never "this transaction was stopped."

## 7. Resolved — `step` excluded from model inputs (user-approved)

**Decision:** `step` is NOT a model input feature. It is used ONLY for the internal time-aware train/test split during training.

- `step` is not collected by any input channel (manual form, API, CSV).
- The time-aware split uses `step ≤ 355` (≈80/20) internally in `training/train.py` only.
- At inference, `step` is never requested, validated, or passed to the model.

This aligns with TRD §5.2 ("include `step` only if it is part of the finalized feature contract") and the user's rule against inventing arbitrary defaults.

---
*Version: v1.0 (approved — Phase 1 finalized). Any change requires updating `models/metadata.json` (Phase 2) and re-running training.*
