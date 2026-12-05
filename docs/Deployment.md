# Deployment Guide

## 1. Deployment approach
Local deployment is the primary requirement for development and college demonstration. Cloud deployment is optional and should be attempted only after the local application is stable.

## 2. Local prerequisites
- Python 3.14 (64-bit, standard CPython)
- Git
- Project dependencies from `requirements.txt`
- Trained model artifacts
- PaySim dataset for training (not necessarily required at runtime if model artifacts are present)

## 3. Local setup
Commands below are a starting template; adjust paths to match the final repository.

### Windows PowerShell
```powershell
git clone <repository-url>
cd ai-fraud-detection

conda create -n fraud-detection python=3.14 -y
conda activate fraud-detection

pip install --only-binary=:all: -r requirements.txt
```

Train the model if artifacts are not already available:
```powershell
python training/train.py
python training/evaluate.py
```

Start the backend in one terminal:
```powershell
uvicorn app.backend.main:app --reload
```

Start the Streamlit frontend in another terminal:
```powershell
streamlit run app/frontend/Home.py
```

The exact module paths may be adjusted when the final folder structure is created.

## 4. Configuration
Provide `.env.example` with non-secret defaults such as API base URL, model path, database path, and logging level. Create a local `.env` if needed and never commit it.

## 5. Optional cloud deployment
The planned option is Streamlit Community Cloud for the frontend and Render for the FastAPI backend. Before deploying:
- Confirm the selected services support the required Python version and dependencies.
- Configure the frontend API URL using environment variables.
- Ensure model artifacts are available to the backend.
- Check SQLite persistence behavior; ephemeral filesystems may not retain data across restarts.
- Do not upload private data or secrets.
- Verify CORS settings and allowed origins. ⚠️ Current backend config uses `allow_origins=["*"]` together with `allow_credentials=True`; this combination is unsafe for any non-local deployment — replace the wildcard with the actual Streamlit origin before cloud deployment.
- Test health, single prediction, and batch prediction after deployment.

Cloud provider features, pricing, and free-tier limits can change. Verify current provider documentation before deployment.

## 6. Release checklist
- [ ] Local setup works from a clean environment.
- [ ] Model artifacts load successfully.
- [ ] Backend health check passes.
- [ ] Frontend can reach the backend.
- [ ] Single and batch predictions work.
- [ ] Environment variables are configured.
- [ ] No secrets or local database files are committed.
- [ ] Known limitations are documented.
- [ ] Demo instructions are ready.

## 7. Rollback
For a college prototype, retain the last known working Git commit and model artifact. If a deployment fails, revert to that commit or use the local setup for the demonstration.
