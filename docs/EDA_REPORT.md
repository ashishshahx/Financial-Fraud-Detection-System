# EDA Report — PaySim Dataset

> Source data: `data/raw/PS_20174392719_1491204439457_log.csv` (6,362,620 rows × 11 columns).
> All numbers below are computed by `training/eda.py`; machine-readable results: `docs/assets/eda/eda_summary.json`.
> Charts: `docs/assets/eda/01…04*.png`. Report date: 2026-12-04. No statistics are hand-entered; regenerate with `python -I training/eda.py` if the data changes.

## 1. Structure & quality

- **Shape:** 6,362,620 rows × 11 columns; 0 missing values; 0 exact duplicate rows.
- **Dtypes:** step (int32), type (category: 5 values), amount (float64), nameOrig/nameDest (string), 4 balance columns (float64), isFraud / isFlaggedFraud (int8).
- **Unique counts:** `nameOrig` 6,353,307 (max repeat 3 — effectively an ID), `nameDest` 2,722,362 (max repeat 113).
- `step` ranges 1–743 (743 unique values, no empty steps) ≈ 31 days of simulated time at 1 hour/step.

## 2. Class distribution (target `isFraud`)

| Class | Rows | Share |
|---|---|---|
| Non-fraud | 6,354,407 | 99.8709% |
| Fraud | 8,213 | 0.1291% |

**Imbalance ratio ≈ 773.7 : 1.** Implication: accuracy is useless as a primary metric; the project must report precision / recall / F1 / PR-AUC and tune the decision threshold (TRD §5.4 already mandates this).

![Type and fraud distribution](assets/eda/01_type_and_fraud_distribution.png)

## 3. Transaction types & fraud concentration

| Type | Rows | % of data | Fraud rows | Fraud rate | Amount median |
|---|---|---|---|---|---|
| CASH_OUT | 2,237,500 | 35.17% | 4,116 | 0.184% | 147,072.18 |
| PAYMENT | 2,151,495 | 33.81% | 0 | 0% | 9,482.19 |
| CASH_IN | 1,399,284 | 21.99% | 0 | 0% | — |
| TRANSFER | 532,909 | 8.38% | 4,097 | 0.769% | 486,308.39 |
| DEBIT | 41,432 | 0.65% | 0 | 0% | — |

**All 8,213 fraud rows are TRANSFER or CASH_OUT.** The other three types are zero-fraud. Fraud is heavily concentrated in high-value movements: fraud TRANSFER median 486,308 vs fraud overall median 441,423, vs global median 74,872.

## 4. Amount distribution

| Statistic | All | Fraud |
|---|---|---|
| Median | 74,871.94 | 441,423.44 |
| Mean | 179,861.90 | 1,467,967.30 |
| p95 | — | 8,006,429.04 |
| p99 | 1,615,979.47 | 10,000,000 (max) |
| Max | 92,445,516.64 | 10,000,000 |

- Fraud amounts are strongly right-skewed with a hard cap at 10,000,000 (simulator artifact).
- Exactly 16 rows have `amount == 0`; **all 16 are fraud** (a simulator artifact, not a data error).

![Amount quantiles by class](assets/eda/02_amount_quantiles_by_class.png)

## 5. Temporal patterns (`step`)

- 1–743 hourly steps; max 51,352 transactions in one step; mean ~11 fraud events per step.
- Daily volume swings massively: day 1 = 574,255 tx (0.047% fraud) vs day 3 = 1,070 tx (28.97% fraud) vs day 31 = 272 tx (100% fraud — 272 rows).
- Several low-volume days show elevated fraud rates (day 18: 1.28%, day 19: 2.27%, day 27: 3.26%, day 30: 2.37%).
- Implication: a **time-aware split is essential**. Splitting at `step ≤ 355` (80/20) gives train 5,113,884 rows / 3,963 fraud (0.0775%) vs test 1,248,736 rows / 4,250 fraud (0.3403%) — test fraud prevalence is **4.4× higher** than train. This is realistic for a temporal split but must be remembered when comparing metrics to a random split.

![Temporal step patterns](assets/eda/03_temporal_step_patterns.png)

## 6. Balance-field behavior & leakage diagnostics

Merchant accounts (`nameDest` starts with `M`): 2,151,495 rows — every one is PAYMENT, zero fraud, all destination balances 0. There are **no merchant origins** (`merchant_orig_count = 0`).

Consistency checks (share of rows where the field behaves "logically"):

| Check | Non-fraud TRANSFER/CASH_OUT (n=2,762,196) | Fraud TRANSFER/CASH_OUT (n=8,213) |
|---|---|---|
| `oldbalanceOrg == 0` | 47.37% | 0.50% |
| `newbalanceOrig == 0` | 90.10% | 98.05% |
| `oldbalanceOrg ≈ amount` | 0.00% | **97.82%** |
| Origin balances consistent | 9.42% | 99.45% |
| Destination unchanged despite nonzero amount | 0.06% | 49.56% |
| Destination balances consistent | 77.42% | 43.50% |

Key signals:

1. **`oldbalanceOrg ≈ amount` at 97.8% in fraud vs 0% in non-fraud** is the single strongest single-field discriminator — the simulator drains the origin fully in fraud.
2. Overall exact-match rates (any class): orig 20.14%, dest 34.17% — the balance fields are noisy by design in the simulator.
3. `isFlaggedFraud` fires on 16 rows, all fraud, all TRANSFER, min amount 353,874.22. Within TRANSFER > 200,000 (409,110 rows, 2,740 fraud), the rule catches **16 of 2,740 (0.58%)** — a near-useless legacy rule, and a rule **derived from the outcome-conditional logic**, so it must not be a model feature (see FEATURE_CONTRACT.md §4).

![Balance patterns and leakage](assets/eda/04_balance_patterns_leakage.png)

## 7. Identifier columns

- `nameOrig`: 6,353,307 unique of 6,362,620 — nearly unique per row (max frequency 3). No predictive signal; carries only random IDs.
- `nameDest`: 2,722,362 unique (max 113). In the step-355 split, **37.19% of test `nameDest` values appeared in training** vs 0.23% for `nameOrig` — but merchant-`M` destinations are 100% PAYMENT/zero-fraud, and no fraud-relevant account recurs enough to learn from. Treat as excluded identifiers.

## 8. Feature–label relationships (summary)

| Signal | Strength | Notes |
|---|---|---|
| `type` ∈ {TRANSFER, CASH_OUT} | Very strong | Necessary condition for fraud in this data |
| `oldbalanceOrg ≈ amount` | Very strong | 97.8% of fraud vs ~0% non-fraud |
| High `amount` | Strong | Fraud median 5.9× overall median |
| `newbalanceOrig == 0` | Moderate | 98% fraud vs 90% non-fraud (within T/C types) |
| `step` (time) | Weak per-row | Distribution shift across days; useful for splitting, weak as a per-row predictor |
| `isFlaggedFraud` | Leakage / trivial | 16 rows; must exclude |

## 9. Limitations found during EDA

1. Balance fields are internally inconsistent by simulator design (only 9.4% of non-fraud origins reconcile) — the model will learn simulator artifacts, not bank behavior.
2. The 16 zero-amount fraud rows and the 10,000,000 fraud cap are artifacts; do not "clean" them into different classes.
3. Test-period fraud prevalence (0.34%) is 4.4× train (0.078%) under the temporal split — metrics on the test set will look different from validation-time estimates.
4. This is post-transaction analysis (balance fields include post-transaction values) — see FEATURE_CONTRACT.md §6 for what that means for the product's claims.

---
*Reproducibility: `python -I training/eda.py` regenerates `docs/assets/eda/eda_summary.json` and the four charts.*
