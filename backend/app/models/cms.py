"""TORENOVATE managed content. Files live in storage; only metadata lives in DB."""
from datetime import datetime, timezone
import re

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(220))
    short_description: Mapped[str] = mapped_column(Text, default="")
    description: Mapped[str] = mapped_column(Text, default="")
    includes_text: Mapped[str] = mapped_column(Text, default="")
    capabilities_text: Mapped[str] = mapped_column(Text, default="")
    # Optional advanced overrides; blank values use automatic SEO templates.
    seo_title: Mapped[str] = mapped_column(String(250), default="")
    seo_description: Mapped[str] = mapped_column(Text, default="")
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    projects: Mapped[list["Project"]] = relationship(back_populates="service")

    @validates("slug")
    def validate_slug(self, key: str, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value or ""):
            raise ValueError("Slug must contain lowercase letters, digits and hyphens only")
        return value

    def __str__(self) -> str:
        return self.title


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    projects: Mapped[list["Project"]] = relationship(back_populates="category")

    @validates("slug")
    def validate_slug(self, key: str, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value or ""):
            raise ValueError("Slug must contain lowercase letters, digits and hyphens only")
        return value

    def __str__(self) -> str:
        return self.title


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(250))
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id", ondelete="RESTRICT"))
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"))
    service: Mapped[Service] = relationship(back_populates="projects")
    category: Mapped[Category] = relationship(back_populates="projects")
    location: Mapped[str] = mapped_column(String(240), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    description: Mapped[str] = mapped_column(Text, default="")
    scope_text: Mapped[str] = mapped_column(Text, default="")
    # Draft, Published, Hidden, Archived; featured is independent.
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True)
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    seo_title: Mapped[str] = mapped_column(String(250), default="")
    seo_description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    images: Mapped[list["ProjectImage"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="ProjectImage.sort_order"
    )

    @validates("slug")
    def validate_slug(self, key: str, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value or ""):
            raise ValueError("Slug must contain lowercase letters, digits and hyphens only")
        return value

    def __str__(self) -> str:
        return self.title


class ProjectImage(Base):
    __tablename__ = "project_images"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    project: Mapped[Project] = relationship(back_populates="images")
    stage: Mapped[str] = mapped_column(String(16), default="after")
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    alt_text: Mapped[str] = mapped_column(String(250), default="")
    file: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    @validates("stage")
    def validate_stage(self, key: str, value: str) -> str:
        if value not in {"before", "during", "after"}:
            raise ValueError("Invalid image stage")
        return value

    def __str__(self) -> str:
        return f"{self.project_id} / {self.stage} / {self.alt_text}"


class PageContent(Base):
    __tablename__ = "page_contents"

    id: Mapped[int] = mapped_column(primary_key=True)
    page_key: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    headline: Mapped[str] = mapped_column(String(300), default="")
    intro: Mapped[str] = mapped_column(Text, default="")
    body: Mapped[str] = mapped_column(Text, default="")
    seo_title: Mapped[str] = mapped_column(String(250), default="")
    seo_description: Mapped[str] = mapped_column(Text, default="")
    published: Mapped[bool] = mapped_column(Boolean, default=False)

    def __str__(self) -> str:
        return self.page_key
