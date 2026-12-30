from datetime import datetime
from decimal import Decimal

from sqlalchemy import JSON, Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

ROLES = ("AUTHOR", "ADMIN")
WORK_TYPES = ("POETRY", "NOVEL", "SHORT_STORY", "ESSAY", "SHAYARI", "ARTICLE", "OTHER")
STATUSES = ("DRAFT", "SUBMITTED", "UNDER_REVIEW", "REVISION_REQUIRED", "APPROVED",
            "REJECTED", "READY_FOR_PUBLICATION", "PUBLISHED")

LongText = Text().with_variant(LONGTEXT(), "mysql")


class User(Base):
    __tablename__ = "users"
    user_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(Enum(*ROLES, name="role", inherit_schema=True), default="AUTHOR")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    session_version: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    profile: Mapped["AuthorProfile | None"] = relationship(back_populates="user", uselist=False)


class AuthorProfile(Base):
    __tablename__ = "author_profiles"
    profile_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), unique=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    profile_photo: Mapped[str | None] = mapped_column(String(500), nullable=True)
    preferred_language: Mapped[str] = mapped_column(String(40), default="English")
    genres: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    user: Mapped[User] = relationship(back_populates="profile")


class Project(Base):
    __tablename__ = "projects"
    project_id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255))
    work_type: Mapped[str] = mapped_column(Enum(*WORK_TYPES, name="work_type", inherit_schema=True))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(Enum(*STATUSES, name="status", inherit_schema=True), default="DRAFT")
    cover_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())


class ManuscriptVersion(Base):
    __tablename__ = "manuscript_versions"
    __table_args__ = (UniqueConstraint("project_id", "version_number"),)
    version_id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.project_id", ondelete="CASCADE"))
    version_number: Mapped[int] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(LongText, default="")
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    change_note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class FormattingProfile(Base):
    __tablename__ = "formatting_profiles"
    profile_id: Mapped[int] = mapped_column(primary_key=True)
    work_type: Mapped[str] = mapped_column(Enum(*WORK_TYPES, name="work_type", inherit_schema=True), unique=True)
    page_size: Mapped[str] = mapped_column(String(20))
    margin_mm: Mapped[int] = mapped_column(Integer)
    font_family: Mapped[str] = mapped_column(String(80))
    font_size_pt: Mapped[Decimal] = mapped_column(Numeric(4, 1))
    line_spacing: Mapped[Decimal] = mapped_column(Numeric(3, 2))
    first_line_indent_em: Mapped[Decimal] = mapped_column(Numeric(3, 1))
    paragraph_spacing_pt: Mapped[int] = mapped_column(Integer)
    new_page_per_chapter: Mapped[bool] = mapped_column(Boolean)
    page_numbers: Mapped[bool] = mapped_column(Boolean)
    guidance: Mapped[list] = mapped_column(JSON)


class Submission(Base):
    __tablename__ = "submissions"
    submission_id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.project_id", ondelete="CASCADE"))
    version_id: Mapped[int] = mapped_column(ForeignKey("manuscript_versions.version_id"))
    author_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    status: Mapped[str] = mapped_column(Enum(*STATUSES, name="status", inherit_schema=True), default="SUBMITTED")
    submitted_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Feedback(Base):
    __tablename__ = "feedback"
    feedback_id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("submissions.submission_id", ondelete="CASCADE"))
    admin_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    feedback_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ExternalSubmission(Base):
    __tablename__ = "external_submissions"
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), index=True)
    publisher: Mapped[str] = mapped_column(String(200))
    title: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(40), default="PLANNED")
    sent_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    followup_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")


class AuthCode(Base):
    __tablename__ = "auth_codes"
    id: Mapped[int] = mapped_column(primary_key=True)
    digest: Mapped[str] = mapped_column(String(64), unique=True)
    purpose: Mapped[str] = mapped_column(String(20))
    email: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(12))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    used_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
