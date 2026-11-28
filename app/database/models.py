
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    JSON,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Project(Base):

    __tablename__ = "projects"

    __table_args__ = (
        UniqueConstraint(
            "platform",
            "external_project_id",
            name="uq_project_platform_external_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    platform: Mapped[str] = mapped_column(
        String(100),
        default="manual",
        nullable=False
    )

    external_project_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    budget: Mapped[str] = mapped_column(
        String(100),
        default="Not specified",
        nullable=False
    )

    project_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(50),
        default="new",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )

    analysis: Mapped["ProjectAnalysis | None"] = relationship(
        back_populates="project",
        uselist=False,
        cascade="all, delete-orphan"
    )

    proposals: Mapped[list["Proposal"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan"
    )


class ProjectAnalysis(Base):

    __tablename__ = "project_analyses"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )

    analysis: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    skill_matching: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    suitability: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    portfolio_projects: Mapped[list] = mapped_column(
        JSON,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    project: Mapped["Project"] = relationship(
        back_populates="analysis"
    )


class Proposal(Base):

    __tablename__ = "proposals"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    proposal_text: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    character_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(50),
        default="draft",
        nullable=False
    )

    requires_user_approval: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )

    project: Mapped["Project"] = relationship(
        back_populates="proposals"
    )
