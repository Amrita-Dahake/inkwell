from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

WorkType = Literal["POETRY", "NOVEL", "SHORT_STORY", "ESSAY", "SHAYARI", "ARTICLE", "OTHER"]


class PasswordIn(BaseModel):
    password: str = Field(min_length=8, max_length=64)

    @field_validator("password")
    @classmethod
    def supported_length(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password exceeds 72 UTF-8 bytes")
        return v


class RegisterIn(PasswordIn):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be empty")
        return v


class EditorialRegisterIn(RegisterIn):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=12, max_length=64)
    code: str = Field(min_length=20, max_length=120)


class ResetRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    role: Literal["AUTHOR", "ADMIN"]


class ResetIn(PasswordIn, ResetRequest):
    code: str = Field(min_length=20, max_length=120)


class ChangePasswordIn(PasswordIn):
    current_password: str = Field(min_length=1, max_length=64)


class LoginIn(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    role: Literal["AUTHOR", "ADMIN"] = "AUTHOR"
    password: str = Field(min_length=1, max_length=64)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    name: str
    email: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileUpdate(BaseModel):
    bio: str | None = Field(default=None, max_length=2000)
    preferred_language: str | None = Field(default=None, max_length=40)
    genres: str | None = Field(default=None, max_length=255)


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    bio: str | None
    preferred_language: str
    genres: str | None


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    work_type: WorkType
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty")
        return v


class ProjectOut(BaseModel):
    project_id: int
    title: str
    work_type: str
    description: str | None
    status: str
    word_count: int
    created_at: datetime
    updated_at: datetime


class ProjectDetail(ProjectOut):
    version_number: int
    content: str


class FormattingProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    work_type: str
    page_size: str
    margin_mm: int
    font_family: str
    font_size_pt: float
    line_spacing: float
    first_line_indent_em: float
    paragraph_spacing_pt: int
    new_page_per_chapter: bool
    page_numbers: bool
    guidance: list
