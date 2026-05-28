from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


Role = Literal["student", "teacher", "admin"]
RegisterRole = Literal["student", "teacher"]


class RegisterRequest(BaseModel):
    fullname: str = Field(min_length=3, max_length=160)
    university_id: str = Field(min_length=2, max_length=64)
    email: str = Field(min_length=5, max_length=180)
    password: str = Field(min_length=8, max_length=128)
    role: RegisterRole
    face_image: str = Field(min_length=100)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if "@" not in normalized or "." not in normalized.rsplit("@", 1)[-1]:
            raise ValueError("Invalid email")
        return normalized


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=180)
    password: str = Field(min_length=1)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if "@" not in normalized or "." not in normalized.rsplit("@", 1)[-1]:
            raise ValueError("Invalid email")
        return normalized


class FaceLoginRequest(BaseModel):
    frame: str = Field(min_length=100)


class UserRead(BaseModel):
    id: int
    fullname: str
    university_id: str
    email: str
    role: Role
    created_at: datetime
    last_seen_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
    confidence: float | None = None


class FaceProbeResponse(BaseModel):
    authenticated: bool
    confidence: float = 0
    message: str
    user: UserRead | None = None
    access_token: str | None = None
    token_type: str = "bearer"


class LoginResponse(TokenResponse):
    pass


class DashboardStats(BaseModel):
    attendance: int
    subjects: list[str]
    groups: list[str] = []


class ActivityLogRead(BaseModel):
    id: int
    user_id: int | None
    action: str
    detail: str
    ip_address: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminSummary(BaseModel):
    total_users: int
    online_users: int
    offline_users: int
    students: int
    teachers: int
    admins: int
    recent_logs: list[ActivityLogRead]
    users: list[UserRead]
