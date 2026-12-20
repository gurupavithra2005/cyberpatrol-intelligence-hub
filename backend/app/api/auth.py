from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import bearer_scheme, current_user
from app.config.database import get_db
from app.models import RevokedToken, User, UserProfile
from app.schemas import LoginRequest, LoginResponse, ProfileResponse, ProfileUpdateRequest, UserResponse
from app.services.audit import append_audit_log
from app.utils.security import create_access_token, decode_access_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["authentication"])


def user_response(user: User, profile: UserProfile | None) -> UserResponse:
    if profile is None:
        profile = UserProfile(user_id=user.id, display_name=user.username, preferences={})
    return UserResponse(
        id=user.id,
        username=user.username,
        role=user.role,
        created_at=user.created_at,
        profile=ProfileResponse(
            display_name=profile.display_name,
            avatar_url=profile.avatar_url,
            preferences=profile.preferences,
        ),
    )


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    user = db.scalar(select(User).where(User.username == payload.username))
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username or password is incorrect")
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    if profile is None:
        profile = UserProfile(user_id=user.id, display_name=user.username, preferences={})
        db.add(profile)
        db.flush()
    token, expires_in = create_access_token(user.id, user.role)
    append_audit_log(db, user_id=user.id, action="auth.login", target_type="user", target_id=str(user.id))
    db.commit()
    return LoginResponse(access_token=token, expires_in=expires_in, user=user_response(user, profile))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> Response:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required")
    token_data = decode_access_token(credentials.credentials)
    token_id = token_data.get("jti") if token_data else None
    expires = token_data.get("exp") if token_data else None
    if not isinstance(token_id, str) or not isinstance(expires, (int, float)):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session is invalid or expired")
    if db.scalar(select(RevokedToken.jti).where(RevokedToken.jti == token_id)) is None:
        db.add(RevokedToken(jti=token_id, user_id=user.id, expires_at=datetime.fromtimestamp(expires, tz=timezone.utc), revoked_at=datetime.now(timezone.utc)))
        append_audit_log(db, user_id=user.id, action="auth.logout", target_type="user", target_id=str(user.id))
        db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(current_user), db: Session = Depends(get_db)) -> UserResponse:
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    return user_response(user, profile)


@router.put("/me/profile", response_model=UserResponse)
def update_my_profile(
    payload: ProfileUpdateRequest,
    response: Response,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    if profile is None:
        profile = UserProfile(user_id=user.id, display_name=payload.display_name.strip(), avatar_url=payload.avatar_url, preferences=payload.preferences)
        db.add(profile)
    else:
        profile.display_name = payload.display_name.strip()
        profile.avatar_url = payload.avatar_url
        profile.preferences = payload.preferences
    append_audit_log(db, user_id=user.id, action="auth.profile.update", target_type="profile", target_id=str(user.id))
    db.commit()
    db.refresh(profile)
    response.headers["Cache-Control"] = "private, no-store"
    return user_response(user, profile)
