"""Phase 2 smoke test: verify artifacts load and inference works (completion criterion)."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import joblib
import pandas as pd

from app.ml.preprocessing import load_encoder, transform

model = joblib.load(PROJECT_ROOT / "models" / "model.joblib")
enc = load_encoder(PROJECT_ROOT / "models" / "preprocessor.joblib")

# Typical PaySim fraud pattern: TRANSFER draining the entire origin balance to an empty account
row = pd.DataFrame([{
    "type": "TRANSFER",
    "amount": 181.0,
    "oldbalanceOrg": 181.0,
    "newbalanceOrig": 0.0,
    "oldbalanceDest": 0.0,
    "newbalanceDest": 0.0,
}])
X = transform(row, enc)
assert X.shape == (1, 10), f"Expected (1, 10), got {X.shape}"
p = float(model.predict_proba(X)[0, 1])
threshold = 0.9818764925003052

print(f"Model loads OK. Feature shape: {X.shape}")
print(f"Sample TRANSFER (full-balance drain) fraud probability: {p:.4f}")
print(f"Label at threshold {threshold:.4f}: {'FRAUD' if p >= threshold else 'NOT_FRAUD'}")
assert 0.0 <= p <= 1.0
print("Phase 2 smoke test PASSED")
