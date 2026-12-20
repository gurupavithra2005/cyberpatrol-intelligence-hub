from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=256)


class UserResponse(BaseModel):
    id: int
    username: str
    role: str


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
