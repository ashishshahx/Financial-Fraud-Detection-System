# AI-Based Financial Fraud Detection System

**Project type:** College-level academic prototype  
**Status:** Phases 0–4 & 6 implemented and execution-verified (2026-12-06); frontend + integration pending  
**Version:** 1.0

## Purpose
This repository contains the project requirements, technical design, implementation plan, testing strategy, deployment notes, and shared terminology for an AI-based financial fraud detection prototype.

## Documentation map
- [Overview](Overview.md) — project summary and development lifecycle
- [PRD](Requirements/PRD.md) — product requirements and acceptance criteria
- [TRD](Requirements/TRD.md) — architecture, technology, data, and API design
- [Implementation Plan](Planning/Implementation_Plan.md) — phases, tasks, and completion criteria
- [Implementation Notes](Implementation.md) — coding conventions and build guidance
- [Testing](Testing.md) — test strategy and validation checklist
- [Deployment](Deployment.md) — local run and optional cloud deployment
- [Glossary](Glossary.md) — project terminology

## Current baseline
- IDE / AI-assisted development environment: Google Antigravity
- Development approach: Hybrid vibe coding (AI-assisted implementation with human review)
- Language: Python 3.14 (64-bit CPython)
- Frontend: Streamlit with custom CSS
- Backend: FastAPI + Uvicorn
- ML: scikit-learn, XGBoost, imbalanced-learn
- Explainability: SHAP
- Data processing: Pandas and NumPy
- Database: SQLite
- Visualization: Plotly
- Model persistence: Joblib
- Testing: Pytest; API checks with Postman
- Version control: Git and GitHub

These documents are the agreed starting point. If implementation reveals a necessary change, update the relevant document rather than silently changing the design.

## Important scope boundary
This is an educational decision-support prototype using simulated PaySim data. It is not a production banking system. It does not connect to live banking systems, use real customer accounts, automatically block payments, or make final autonomous fraud decisions.
