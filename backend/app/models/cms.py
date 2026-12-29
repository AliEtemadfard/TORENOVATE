"""TORENOVATE managed content. Files live in storage; only metadata lives in DB."""

import re
from datetime import UTC, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base

PRIMARY_SERVICE_SLUGS = {
    "general-contracting",
    "basement-renovation",
    "kitchen-renovation",
    "bathroom-renovation",
    "exterior-decks",
}

project_related_services = Table(
    "project_related_services",
    Base.metadata,
    Column("project_id", ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    Column("service_id", ForeignKey("services.id", ondelete="RESTRICT"), primary_key=True),
)

project_related_projects = Table(
    "project_related_projects",
    Base.metadata,
    Column("project_id", ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    Column("related_project_id", ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    CheckConstraint("project_id <> related_project_id", name="related_project_not_self"),
)


def utc_now() -> datetime:
    return datetime.now(UTC)


class Service(Base):
    __tablename__ = "services"
    __table_args__ = (Index("ix_services_slug", "slug"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True)
    title: Mapped[str] = mapped_column(String(220))
    short_description: Mapped[str] = mapped_column(Text, default="")
    overview_heading: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text, default="")
    includes_text: Mapped[str] = mapped_column(Text, default="")
    capabilities_text: Mapped[str] = mapped_column(Text, default="")
    expectations_text: Mapped[str] = mapped_column(Text, default="")
    scope_groups: Mapped[list] = mapped_column(JSON, default=list)
    cover_image: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    cover_image_alt: Mapped[str] = mapped_column(String(250), default="")
    cover_image_caption: Mapped[str | None] = mapped_column(Text)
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


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (Index("ix_projects_slug", "slug"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True)
    title: Mapped[str] = mapped_column(String(250))
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id", ondelete="RESTRICT"))
    service: Mapped[Service] = relationship(back_populates="projects")
    location: Mapped[str] = mapped_column(String(240), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    description: Mapped[str] = mapped_column(Text, default="")
    objectives_text: Mapped[str] = mapped_column(Text, default="")
    scope_text: Mapped[str] = mapped_column(Text, default="")
    details_text: Mapped[str] = mapped_column(Text, default="")
    gallery_layout: Mapped[str] = mapped_column(String(32), default="final-only")
    # Draft, Published, Hidden, Archived; featured is independent.
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True)
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    cover_image_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "project_images.id",
            ondelete="SET NULL",
            use_alter=True,
            name="fk_projects_cover_image_id_project_images",
        ),
        nullable=True,
    )
    seo_title: Mapped[str] = mapped_column(String(250), default="")
    seo_description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    images: Mapped[list["ProjectImage"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ProjectImage.sort_order",
        foreign_keys="ProjectImage.project_id",
    )
    cover_image: Mapped["ProjectImage | None"] = relationship(
        foreign_keys=[cover_image_id], post_update=True
    )
    related_services: Mapped[list[Service]] = relationship(
        secondary=project_related_services, lazy="selectin"
    )
    related_projects: Mapped[list["Project"]] = relationship(
        secondary=project_related_projects,
        primaryjoin=id == project_related_projects.c.project_id,
        secondaryjoin=id == project_related_projects.c.related_project_id,
        lazy="selectin",
    )

    @validates("slug")
    def validate_slug(self, key: str, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value or ""):
            raise ValueError("Slug must contain lowercase letters, digits and hyphens only")
        return value

    @validates("status")
    def validate_status(self, key: str, value: str) -> str:
        if value not in {"draft", "published", "hidden", "archived"}:
            raise ValueError("Invalid project visibility")
        return value

    @validates("gallery_layout")
    def validate_gallery_layout(self, key: str, value: str) -> str:
        if value not in {"before-during-after", "before-after", "final-only"}:
            raise ValueError("Invalid gallery layout")
        return value

    @validates("service")
    def validate_primary_taxonomy(self, key: str, value):
        if value is not None and value.slug not in PRIMARY_SERVICE_SLUGS:
            raise ValueError("Projects must use one of the five primary services")
        return value

    def __str__(self) -> str:
        return self.title


class ProjectImage(Base):
    __tablename__ = "project_images"
    __table_args__ = (Index("ix_project_images_project_order", "project_id", "sort_order", "id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    project: Mapped[Project] = relationship(back_populates="images", foreign_keys=[project_id])
    stage: Mapped[str] = mapped_column(String(16), default="after")
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    alt_text: Mapped[str] = mapped_column(String(250), default="")
    caption: Mapped[str] = mapped_column(Text, default="")
    illustrative: Mapped[bool] = mapped_column(Boolean, default=False)
    file: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    @validates("stage")
    def validate_stage(self, key: str, value: str) -> str:
        if value not in {"before", "during", "after", "final"}:
            raise ValueError("Invalid image stage")
        return value

    def __str__(self) -> str:
        return f"{self.project_id} / {self.stage} / {self.alt_text}"


class PageContent(Base):
    __tablename__ = "page_contents"
    __table_args__ = (Index("ix_page_contents_page_key", "page_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    page_key: Mapped[str] = mapped_column(String(80), unique=True)
    headline: Mapped[str] = mapped_column(String(300), default="")
    intro: Mapped[str] = mapped_column(Text, default="")
    body: Mapped[str] = mapped_column(Text, default="")
    seo_title: Mapped[str] = mapped_column(String(250), default="")
    seo_description: Mapped[str] = mapped_column(Text, default="")
    structured_data: Mapped[dict] = mapped_column(JSON, default=dict)
    published: Mapped[bool] = mapped_column(Boolean, default=False)

    def __str__(self) -> str:
        return self.page_key


class QuoteRequest(Base):
    """Private customer inquiry; never exposed through a public read endpoint."""

    __tablename__ = "quote_requests"
    __table_args__ = (Index("ix_quote_requests_created_at", "created_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254))
    phone: Mapped[str] = mapped_column(String(50), default="")
    location: Mapped[str] = mapped_column(String(200), default="")
    service_slug: Mapped[str] = mapped_column(String(120), default="")
    project_slug: Mapped[str] = mapped_column(String(160), default="")
    timing: Mapped[str] = mapped_column(String(80), default="")
    description: Mapped[str] = mapped_column(Text)
    budget: Mapped[str] = mapped_column(String(120), default="")
    status: Mapped[str] = mapped_column(String(20), default="new", index=True)
    idempotency_key: Mapped[str] = mapped_column(String(80), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    @validates("status")
    def validate_status(self, key: str, value: str) -> str:
        if value not in {"new", "reviewed", "contacted", "closed"}:
            raise ValueError("Invalid inquiry status")
        return value

    def __str__(self) -> str:
        return f"{self.name} / {self.created_at:%Y-%m-%d}"
