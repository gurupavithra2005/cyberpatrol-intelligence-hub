from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ProfileResponse(BaseModel):
    display_name: str
    avatar_url: str | None
    preferences: dict[str, Any]


class ProfileUpdateRequest(BaseModel):
    display_name: str = Field(min_length=1, max_length=120)
    avatar_url: str | None = Field(default=None, max_length=1000)
    preferences: dict[str, Any] = Field(default_factory=dict)


class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    created_at: datetime
    profile: ProfileResponse


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=256)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class ConfigItemRequest(BaseModel):
    section: str = Field(min_length=1, max_length=120)
    item: dict[str, object]


class HealthResponse(BaseModel):
    status: str
    database: str
    ollama: str
    ollama_url: str
