"""
FastAPI Backend - AI-BA Assistant
Multi-tenant architecture with JWT authentication
Fase 1: ETL Pipeline
"""
import os
import uuid
from datetime import timedelta
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, EmailStr
import uvicorn

from models import Base, User, Project, DataFile, DataProfile, ETLPlan
from auth import (
    UserRegister, UserLogin, Token,
    register_user, authenticate_user, get_current_user,
    create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
)
from data_profiler import profile_data
from etl_planner import generate_etl_plan, parse_etl_plan
from etl_core import execute_etl_plan

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/ai_ba_db")
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)

# FastAPI app
app = FastAPI(
    title="AI Business Analyst Assistant",
    description="Multi-tenant ETL and Analysis platform with AI",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==================== SCHEMAS ====================

class ProjectCreate(BaseModel):
    project_name: str
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    id: int
    project_name: str
    description: Optional[str]
    
    class Config:
        from_attributes = True


class ETLPlanResponse(BaseModel):
    id: int
    plan_name: str
    version: int
    is_active: bool
    plan_json: dict
    executed_count: int
    
    class Config:
        from_attributes = True


# ==================== AUTHENTICATION ENDPOINTS ====================

@app.post("/register", response_model=Token)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Register a new user
    
    Returns JWT token for immediate use
    """
    user = register_user(db, user_data)
    
    if not user:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id
    }


@app.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Login with username and password
    
    Returns JWT token
    """
    user = authenticate_user(db, credentials.username, credentials.password)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id
    }


# ==================== PROJECT ENDPOINTS ====================

def get_current_user_from_header(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)) -> User:
    """Extract and validate JWT from Authorization header"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authorization scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    user = get_current_user(db, token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    return user


@app.post("/projects", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Create a new project for the current user
    
    Requires: Authorization: Bearer <token>
    """
    new_project = Project(
        user_id=current_user.id,
        project_name=project.project_name,
        description=project.description
    )
    
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    
    return new_project


@app.get("/projects", response_model=list[ProjectResponse])
def list_projects(
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    List all projects for the current user
    
    Requires: Authorization: Bearer <token>
    """
    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    return projects


# ==================== FILE UPLOAD & PROFILING ====================

@app.post("/upload_file")
def upload_file(
    project_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Upload a data file (CSV or Excel) to a project
    
    - Saves file to uploads/<user_id>/<project_id>/
    - Generates data profile automatically
    - Returns profile JSON
    
    Requires: Authorization: Bearer <token>
    """
    
    # Verify project belongs to user
    project = db.query(Project).filter(
        (Project.id == project_id) & (Project.user_id == current_user.id)
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Validate file type
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported")
    
    # Create upload directory
    upload_dir = os.path.join(
        "backend/uploads",
        str(current_user.id),
        str(project_id)
    )
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save file with unique name
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    
    # Create DataFile record
    data_file = DataFile(
        user_id=current_user.id,
        project_id=project_id,
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_type=file.filename.split('.')[-1].lower()
    )
    
    db.add(data_file)
    db.commit()
    db.refresh(data_file)
    
    # Profile the data
    profile = profile_data(file_path)
    
    if "error" not in profile:
        # Save profile to database
        data_profile = DataProfile(
            data_file_id=data_file.id,
            profile_json=profile
        )
        db.add(data_profile)
        db.commit()
    
    return {
        "file_id": data_file.id,
        "filename": file.filename,
        "upload_status": "success",
        "profile": profile
    }


# ==================== ETL PLAN ENDPOINTS ====================

@app.post("/etl_plan/generate")
def generate_etl_plan_endpoint(
    file_id: int,
    plan_name: str = "Auto_Limpieza",
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Generate an ETL plan from a data file profile
    
    The AI analyzes the profile and generates a transformation plan
    
    Requires: Authorization: Bearer <token>
    """
    
    # Get data file and verify ownership
    data_file = db.query(DataFile).filter(
        (DataFile.id == file_id) & (DataFile.user_id == current_user.id)
    ).first()
    
    if not data_file:
        raise HTTPException(status_code=404, detail="Data file not found")
    
    # Get profile
    profile = db.query(DataProfile).filter(
        DataProfile.data_file_id == file_id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=400, detail="Data profile not found. Try uploading again.")
    
    # Generate plan
    plan = generate_etl_plan(profile.profile_json, plan_name=plan_name)
    
    if "error" in plan:
        raise HTTPException(status_code=400, detail=plan["error"])
    
    # Save plan to database
    etl_plan = ETLPlan(
        user_id=current_user.id,
        project_id=data_file.project_id,
        data_file_id=file_id,
        plan_name=plan_name,
        version=1,
        is_active=False,
        plan_json=plan
    )
    
    db.add(etl_plan)
    db.commit()
    db.refresh(etl_plan)
    
    return {
        "plan_id": etl_plan.id,
        "plan": plan,
        "message": "Plan generated successfully. Review and execute when ready."
    }


@app.post("/etl_plan/{plan_id}/execute")
def execute_etl_endpoint(
    plan_id: int,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Execute an ETL plan and save processed data to Parquet
    
    Requires: Authorization: Bearer <token>
    """
    
    # Get plan and verify ownership
    plan = db.query(ETLPlan).filter(
        (ETLPlan.id == plan_id) & (ETLPlan.user_id == current_user.id)
    ).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="ETL plan not found")
    
    # Get source file
    data_file = db.query(DataFile).filter(
        DataFile.id == plan.data_file_id
    ).first()
    
    if not data_file:
        raise HTTPException(status_code=404, detail="Source data file not found")
    
    # Create output directory
    output_dir = os.path.join(
        "backend/processed_data",
        str(current_user.id),
        str(plan.project_id)
    )
    
    # Execute plan
    result = execute_etl_plan(
        data_file.file_path,
        plan.plan_json,
        output_dir
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Execution failed"))
    
    # Update plan record
    plan.executed_count += 1
    plan.output_parquet_path = result["output_parquet_path"]
    plan.is_active = True
    db.commit()
    
    return {
        "success": True,
        "plan_id": plan_id,
        "output_parquet_path": result["output_parquet_path"],
        "execution_log": result["execution_log"],
        "statistics": result["statistics"]
    }


@app.put("/etl_plan/{plan_id}")
def update_etl_plan(
    plan_id: int,
    updated_plan: dict,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Update an ETL plan (RLHF feedback)
    
    User can correct the plan, which creates a new version.
    The updated plan becomes the active (best) version.
    
    Requires: Authorization: Bearer <token>
    """
    
    # Get original plan and verify ownership
    original_plan = db.query(ETLPlan).filter(
        (ETLPlan.id == plan_id) & (ETLPlan.user_id == current_user.id)
    ).first()
    
    if not original_plan:
        raise HTTPException(status_code=404, detail="ETL plan not found")
    
    # Validate updated plan
    validation = parse_etl_plan(updated_plan)
    if not validation.get("valid"):
        raise HTTPException(status_code=400, detail=validation.get("error"))
    
    # Create new version
    new_version = original_plan.version + 1
    new_plan = ETLPlan(
        user_id=current_user.id,
        project_id=original_plan.project_id,
        data_file_id=original_plan.data_file_id,
        plan_name=f"{original_plan.plan_name}_v{new_version}",
        version=new_version,
        is_active=True,  # Mark as best version
        plan_json=updated_plan
    )
    
    # Deactivate old versions
    old_plans = db.query(ETLPlan).filter(
        (ETLPlan.data_file_id == original_plan.data_file_id) &
        (ETLPlan.user_id == current_user.id)
    ).all()
    for old_plan in old_plans:
        old_plan.is_active = False
    
    db.add(new_plan)
    db.commit()
    db.refresh(new_plan)
    
    return {
        "success": True,
        "plan_id": new_plan.id,
        "new_version": new_version,
        "message": f"Plan updated to v{new_version}. This version is now active for similar data.",
        "plan": new_plan.plan_json
    }


@app.get("/etl_plan/{plan_id}")
def get_etl_plan(
    plan_id: int,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db)
):
    """
    Get ETL plan details
    
    Requires: Authorization: Bearer <token>
    """
    
    plan = db.query(ETLPlan).filter(
        (ETLPlan.id == plan_id) & (ETLPlan.user_id == current_user.id)
    ).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="ETL plan not found")
    
    return {
        "id": plan.id,
        "plan_name": plan.plan_name,
        "version": plan.version,
        "is_active": plan.is_active,
        "executed_count": plan.executed_count,
        "plan": plan.plan_json
    }


# ==================== HEALTH CHECK ====================

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "ai-ba-assistant-backend"}


# ==================== RUN ====================

if __name__ == "__main__":
    port = int(os.getenv("BACKEND_PORT", "8000"))
    host = os.getenv("BACKEND_HOST", "127.0.0.1")
    
    print(f"""
    ╔════════════════════════════════════════╗
    ║   AI Business Analyst Assistant        ║
    ║   Backend API Server (Fase 1)          ║
    ╚════════════════════════════════════════╝
    
    📊 Server starting...
    🔗 URL: http://{host}:{port}
    📚 Docs: http://{host}:{port}/docs
    🗄️  Database: {DATABASE_URL}
    """)
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=True
    )
