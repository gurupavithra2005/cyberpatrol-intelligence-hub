import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(os.getenv("CYBERPATROL_DATA_DIR", str(PROJECT_ROOT / "data"))).resolve()
CONFIG_DIR = Path(os.getenv("CYBERPATROL_CONFIG_DIR", str(PROJECT_ROOT / "config"))).resolve()
EVIDENCE_DIR = DATA_DIR / "evidence"
EXPORTS_DIR = DATA_DIR / "exports"
NOTICES_DIR = DATA_DIR / "notices"
TEMPLATES_DIR = DATA_DIR / "templates"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(DATA_DIR / 'cyberpatrol.db').as_posix()}")
SECRET_KEY = os.getenv("CYBERPATROL_SECRET_KEY", "local-development-only-change-this-secret")
ACCESS_TOKEN_MINUTES = int(os.getenv("CYBERPATROL_ACCESS_TOKEN_MINUTES", "60"))
OLLAMA_URL = os.getenv("CYBERPATROL_OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("CYBERPATROL_OLLAMA_MODEL", "llama3.1")
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CYBERPATROL_CORS_ORIGINS", "http://localhost:5173,http://localhost:8080").split(",")
    if origin.strip()
]


def ensure_local_directories() -> None:
    for folder in (DATA_DIR, EVIDENCE_DIR, EVIDENCE_DIR / "screenshots", EXPORTS_DIR, NOTICES_DIR, TEMPLATES_DIR, CONFIG_DIR):
        folder.mkdir(parents=True, exist_ok=True)
