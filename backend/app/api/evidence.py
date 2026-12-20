from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from app.api.dependencies import current_user
from app.models import User
from app.services.evidence import resolve_evidence_file

router = APIRouter(prefix="/api/evidence", tags=["evidence"])


@router.get("/{file_path:path}")
def get_evidence(file_path: str, _user: User = Depends(current_user)) -> FileResponse:
    try:
        file = resolve_evidence_file(file_path)
    except (FileNotFoundError, OSError, ValueError) as exc:
        raise HTTPException(status_code=404, detail="Evidence file was not found") from exc
    return FileResponse(file, filename=file.name, background=BackgroundTask(lambda: None))
