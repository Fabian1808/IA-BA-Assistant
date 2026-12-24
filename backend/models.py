"""Modelos de base de datos del asistente ETL.

Aislamiento multi-usuario mediante ``user_id`` en proyectos, archivos y planes.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def _now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=_now)
    updated_at = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    projects = relationship(
        "Project", back_populates="owner", cascade="all, delete-orphan"
    )


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_name = Column(String(255), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), default=_now)
    updated_at = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    owner = relationship("User", back_populates="projects")
    data_files = relationship(
        "DataFile", back_populates="project", cascade="all, delete-orphan"
    )
    etl_plans = relationship(
        "ETLPlan", back_populates="project", cascade="all, delete-orphan"
    )


class DataFile(Base):
    __tablename__ = "data_files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_type = Column(String(20))
    file_size_bytes = Column(Integer)
    row_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=_now)

    project = relationship("Project", back_populates="data_files")
    data_profile = relationship(
        "DataProfile",
        uselist=False,
        back_populates="data_file",
        cascade="all, delete-orphan",
    )


class DataProfile(Base):
    __tablename__ = "data_profiles"

    id = Column(Integer, primary_key=True, index=True)
    data_file_id = Column(Integer, ForeignKey("data_files.id"), nullable=False, index=True)
    profile_json = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)

    data_file = relationship("DataFile", back_populates="data_profile")


class ETLPlan(Base):
    __tablename__ = "etl_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    data_file_id = Column(Integer, ForeignKey("data_files.id"), nullable=False, index=True)

    plan_name = Column(String(255), nullable=False)
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=False)
    plan_json = Column(JSON, nullable=False)

    executed_count = Column(Integer, default=0)
    last_executed_at = Column(DateTime(timezone=True))
    output_parquet_path = Column(String(512))

    created_at = Column(DateTime(timezone=True), default=_now)
    updated_at = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    project = relationship("Project", back_populates="etl_plans")
