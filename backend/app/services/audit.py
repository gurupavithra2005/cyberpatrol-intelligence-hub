from typing import Any

from sqlalchemy.orm import Session

from app.models import AuditLog


def append_audit_log(
    db: Session,
    *,
    action: str,
    target_type: str,
    user_id: int | None = None,
    target_id: str | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    db.add(AuditLog(user_id=user_id, action=action, target_type=target_type, target_id=target_id, details=details))
