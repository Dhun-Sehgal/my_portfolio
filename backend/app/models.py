"""Database tables.

Content tables hold the owner's DRAFT. Visitors are only ever served the newest
row of `publications`, a frozen copy made when the owner presses Publish.
"""
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, LargeBinary, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Owner(Base):
    __tablename__ = "owner"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    # Raised on password change or logout, which ends every open session.
    session_version: Mapped[int] = mapped_column(Integer, default=1)


class LoginAttempt(Base):
    __tablename__ = "login_attempts"
    id: Mapped[int] = mapped_column(primary_key=True)
    ip: Mapped[str] = mapped_column(String(64), index=True)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)


class SiteText(Base):
    __tablename__ = "site_text"
    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    value: Mapped[object] = mapped_column(JSON)


class Ordered:
    id: Mapped[int] = mapped_column(primary_key=True)
    position: Mapped[int] = mapped_column(Integer, default=0)
    visible: Mapped[bool] = mapped_column(Boolean, default=True)


class Project(Ordered, Base):
    __tablename__ = "projects"
    title: Mapped[str] = mapped_column(String(140))
    subtitle: Mapped[str] = mapped_column(String(300), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(120), default="")
    role: Mapped[str] = mapped_column(String(120), default="")
    dataset: Mapped[str] = mapped_column(String(200), default="")
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    accent: Mapped[str] = mapped_column(String(20), default="lavender")
    cover: Mapped[str] = mapped_column(String(200), default="")
    cover_alt: Mapped[str] = mapped_column(String(200), default="")
    gallery: Mapped[list] = mapped_column(JSON, default=list)
    tech: Mapped[list] = mapped_column(JSON, default=list)
    overview: Mapped[str] = mapped_column(Text, default="")
    challenge: Mapped[str] = mapped_column(Text, default="")
    approach: Mapped[str] = mapped_column(Text, default="")
    approach_points: Mapped[list] = mapped_column(JSON, default=list)
    implementation: Mapped[str] = mapped_column(Text, default="")
    implementation_points: Mapped[list] = mapped_column(JSON, default=list)
    highlight: Mapped[str] = mapped_column(Text, default="")
    metrics: Mapped[list] = mapped_column(JSON, default=list)
    results: Mapped[str] = mapped_column(Text, default="")
    learned: Mapped[list] = mapped_column(JSON, default=list)
    next_steps: Mapped[str] = mapped_column(Text, default="")
    github_url: Mapped[str] = mapped_column(String(500), default="")
    demo_url: Mapped[str] = mapped_column(String(500), default="")
    report_url: Mapped[str] = mapped_column(String(500), default="")


class Experience(Ordered, Base):
    __tablename__ = "experiences"
    role: Mapped[str] = mapped_column(String(140))
    organisation: Mapped[str] = mapped_column(String(140), default="")
    dates: Mapped[str] = mapped_column(String(80), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    compare_title: Mapped[str] = mapped_column(String(140), default="")
    compare_a_label: Mapped[str] = mapped_column(String(80), default="")
    compare_a: Mapped[float | None] = mapped_column(nullable=True)
    compare_b_label: Mapped[str] = mapped_column(String(80), default="")
    compare_b: Mapped[float | None] = mapped_column(nullable=True)
    metrics: Mapped[list] = mapped_column(JSON, default=list)
    points: Mapped[list] = mapped_column(JSON, default=list)


class SkillCategory(Ordered, Base):
    __tablename__ = "skill_categories"
    name: Mapped[str] = mapped_column(String(80))
    accent: Mapped[str] = mapped_column(String(20), default="lavender")


class Skill(Ordered, Base):
    __tablename__ = "skills"
    category_id: Mapped[int] = mapped_column(ForeignKey("skill_categories.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    icon: Mapped[str] = mapped_column(String(200), default="code")


class Goal(Ordered, Base):
    __tablename__ = "goals"
    title: Mapped[str] = mapped_column(String(120))
    note: Mapped[str] = mapped_column(String(240), default="")
    icon: Mapped[str] = mapped_column(String(200), default="spark")


class SocialLink(Ordered, Base):
    __tablename__ = "social_links"
    label: Mapped[str] = mapped_column(String(60))
    detail: Mapped[str] = mapped_column(String(120), default="")
    url: Mapped[str] = mapped_column(String(500))
    icon: Mapped[str] = mapped_column(String(200), default="people")


class Media(Base):
    __tablename__ = "media"
    # Stored in the database so uploads survive redeploys on hosts with temporary disks.
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    filename: Mapped[str] = mapped_column(String(120))
    mime: Mapped[str] = mapped_column(String(30))
    width: Mapped[int]
    height: Mapped[int]
    size: Mapped[int]
    data: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Publication(Base):
    __tablename__ = "publications"
    id: Mapped[int] = mapped_column(primary_key=True)
    public: Mapped[dict] = mapped_column(JSON)  # what visitors receive
    full: Mapped[dict] = mapped_column(JSON, deferred=True)  # includes hidden items; owner-only, for restoring
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
