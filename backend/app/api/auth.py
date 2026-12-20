from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import current_user
from app.config.database import get_db
from app.models import User
from app.schemas import LoginRequest, LoginResponse, UserResponse
from app.services.audit import append_audit_log
from app.utils.security import create_access_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    user = db.scalar(select(User).where(User.username == payload.username))
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username or password is incorrect")
    token, expires_in = create_access_token(user.id, user.role)
    append_audit_log(db, user_id=user.id, action="auth.login", target_type="user", target_id=str(user.id))
    db.commit()
    return LoginResponse(access_token=token, expires_in=expires_in, user=UserResponse(id=user.id, username=user.username, role=user.role))


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(current_user)) -> UserResponse:
    return UserResponse(id=user.id, username=user.username, role=user.role)
