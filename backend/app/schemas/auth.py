from datetime import datetime

from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    username: str
    password: str
    display_name: str
    email: str | None = None
    role_id: str
    is_active: bool = True


class UserUpdate(BaseModel):
    display_name: str | None = None
    email: str | None = None
    role_id: str | None = None
    is_active: bool | None = None
    password: str | None = None


class RoleResponse(BaseModel):
    id: str
    name: str
    description: str | None
    permissions: list[str]
    menu_keys: list[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class UserResponse(BaseModel):
    id: str
    username: str
    display_name: str
    email: str | None
    role_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    role: RoleResponse | None = None

    model_config = {"from_attributes": True}
