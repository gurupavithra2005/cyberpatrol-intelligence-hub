# CyberPatrol AI local backend

FastAPI + SQLAlchemy API for the local-first Phase 1 shell. It creates its database tables on startup, stores evidence outside the frontend's public directory, and protects evidence/config routes with signed bearer tokens. Fraud categories and scoring criteria are loaded from the editable JSON files in `../config/`.
