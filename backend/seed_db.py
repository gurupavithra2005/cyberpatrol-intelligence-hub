import os
import sys
from pathlib import Path

from sqlalchemy import select

BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))

from app.config.database import SessionLocal, engine  # noqa: E402
from app.config.settings import ensure_local_directories  # noqa: E402
from app.models import Base, BlacklistEntry, CyberIndicator, User  # noqa: E402
from app.services.audit import append_audit_log  # noqa: E402
from app.utils.security import hash_password  # noqa: E402


def main() -> None:
    ensure_local_directories()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        accounts = [
            ("admin", "admin", os.getenv("CYBERPATROL_ADMIN_PASSWORD", "ChangeMe!Admin2026")),
            ("analyst", "analyst", os.getenv("CYBERPATROL_ANALYST_PASSWORD", "ChangeMe!Analyst2026")),
        ]
        user_ids: dict[str, int] = {}
        for username, role, password in accounts:
            user = db.scalar(select(User).where(User.username == username))
            if user is None:
                user = User(username=username, role=role, hashed_password=hash_password(password))
                db.add(user)
                db.flush()
                append_audit_log(db, user_id=user.id, action="seed.account.created", target_type="user", target_id=str(user.id))
            user_ids[username] = user.id
        if db.scalar(select(BlacklistEntry.id).where(BlacklistEntry.domain_or_indicator == "demo-reported.example").limit(1)) is None:
            db.add_all(
                [
                    BlacklistEntry(domain_or_indicator="demo-reported.example", source_name="Local training fixture", reason_category="Reported domain", reliability_confidence=0.8, status="Reported", previous_action="Training fixture only"),
                    BlacklistEntry(domain_or_indicator="training-payee@upi", source_name="Local training fixture", reason_category="Reported payment identifier", reliability_confidence=0.7, status="Reported", previous_action="Training fixture only"),
                ]
            )
            db.add_all(
                [
                    CyberIndicator(indicator_type="domain", raw_value="demo-reported.example", normalized_value="demo-reported.example", extraction_method="regex", confidence=0.8, status="Previously Reported"),
                    CyberIndicator(indicator_type="upi_id", raw_value="training-payee@upi", normalized_value="training-payee@upi", extraction_method="regex", confidence=0.7, status="Previously Reported"),
                ]
            )
        db.commit()
        print("CyberPatrol AI local accounts and explicitly marked training fixtures are ready.")
        print("Default development credentials: admin / ChangeMe!Admin2026; analyst / ChangeMe!Analyst2026")
        print("Set CYBERPATROL_ADMIN_PASSWORD and CYBERPATROL_ANALYST_PASSWORD before seeding to override.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
