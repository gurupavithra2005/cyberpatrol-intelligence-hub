import os
import secrets
import sys
from pathlib import Path

from sqlalchemy import select

BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))

from app.config.database import SessionLocal, engine  # noqa: E402
from app.config.settings import ensure_local_directories  # noqa: E402
from app.models import Base, BlacklistEntry, CyberIndicator, User, UserProfile  # noqa: E402
from app.services.audit import append_audit_log  # noqa: E402
from app.utils.security import hash_password  # noqa: E402


def main() -> None:
    ensure_local_directories()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    generated_passwords: list[tuple[str, str]] = []
    try:
        accounts = [
            ("admin", "admin", os.getenv("CYBERPATROL_ADMIN_PASSWORD")),
            ("analyst", "analyst", os.getenv("CYBERPATROL_ANALYST_PASSWORD")),
        ]
        for username, role, configured_password in accounts:
            user = db.scalar(select(User).where(User.username == username))
            if user is None:
                password = configured_password or secrets.token_urlsafe(24)
                user = User(username=username, role=role, hashed_password=hash_password(password))
                db.add(user)
                db.flush()
                db.add(UserProfile(user_id=user.id, display_name=username.title(), preferences={}))
                append_audit_log(db, user_id=user.id, action="seed.account.created", target_type="user", target_id=str(user.id))
                if not configured_password:
                    generated_passwords.append((username, password))
            elif db.scalar(select(UserProfile.id).where(UserProfile.user_id == user.id)) is None:
                db.add(UserProfile(user_id=user.id, display_name=username.title(), preferences={}))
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
        print("CyberPatrol AI local accounts, profiles, and explicitly marked training fixtures are ready.")
        if generated_passwords:
            print("Save these randomly generated passwords now. They are shown only for accounts created by this run:")
            for username, password in generated_passwords:
                print(f"  {username}: {password}")
        if not generated_passwords:
            print("No account password was printed: existing account credentials were preserved.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
