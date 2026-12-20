import json
from urllib.error import URLError
from urllib.request import urlopen

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.settings import OLLAMA_URL

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Local database is unavailable") from exc
    ollama_status = "unavailable"
    try:
        with urlopen(f"{OLLAMA_URL}/api/tags", timeout=1.5) as response:
            if response.status == 200:
                json.load(response)
                ollama_status = "reachable"
    except (URLError, TimeoutError, ValueError, OSError):
        pass
    return {"status": "ok", "database": "connected", "ollama": ollama_status, "ollama_url": OLLAMA_URL}
