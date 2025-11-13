"""
Database Models for AI-BA Assistant
Multi-tenant, isolated by user_id
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """User model for multi-tenant isolation"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    feedback_analyses = relationship("FeedbackAnalysis", back_populates="user", cascade="all, delete-orphan")


class Project(Base):
    """Project model - Scoped to user_id"""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_name = Column(String(255), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("User", back_populates="projects")
    data_files = relationship("DataFile", back_populates="project", cascade="all, delete-orphan")
    etl_plans = relationship("ETLPlan", back_populates="project", cascade="all, delete-orphan")


class DataFile(Base):
    """Uploaded data files - Scoped to user_id/project_id"""
    __tablename__ = "data_files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_type = Column(String(20))  # csv, excel, parquet
    file_size_bytes = Column(Integer)
    row_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="data_files")
    data_profile = relationship("DataProfile", uselist=False, back_populates="data_file", cascade="all, delete-orphan")


class DataProfile(Base):
    """Data profile - Metadata of uploaded files"""
    __tablename__ = "data_profiles"

    id = Column(Integer, primary_key=True, index=True)
    data_file_id = Column(Integer, ForeignKey("data_files.id"), nullable=False, index=True)
    profile_json = Column(JSON, nullable=False)  # Full profile with columns, types, missing values, language
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    data_file = relationship("DataFile", back_populates="data_profile")


class ETLPlan(Base):
    """ETL Transformation Plans - RLHF enabled"""
    __tablename__ = "etl_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    data_file_id = Column(Integer, ForeignKey("data_files.id"), nullable=False, index=True)
    
    plan_name = Column(String(255), nullable=False)
    version = Column(Integer, default=1)  # v1, v2, v3... for versioning
    is_active = Column(Boolean, default=False)  # Mark best version
    
    # The actual plan JSON
    plan_json = Column(JSON, nullable=False)  # column_mapping, steps
    
    # Execution tracking
    executed_count = Column(Integer, default=0)
    last_executed_at = Column(DateTime)
    output_parquet_path = Column(String(512))  # Path to processed data
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="etl_plans")


class AnalysisResult(Base):
    """Results from analysis runs - Stores queries and outputs"""
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    
    prompt = Column(Text, nullable=False)
    analysis_plan_json = Column(JSON)  # Polars queries + Streamlit layout
    query_results = Column(JSON)  # Results from executed queries
    
    created_at = Column(DateTime, default=datetime.utcnow)


class FeedbackAnalysis(Base):
    """RLHF Feedback for analysis responses - Learn from corrections"""
    __tablename__ = "feedback_analysis"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    
    question = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    ai_is_correct = Column(Boolean, default=False)  # True if 👍, False if 👎
    
    # Corrected response by user (if marked as incorrect)
    corrected_response = Column(Text)
    correction_provided_by_analyst = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="feedback_analyses")
