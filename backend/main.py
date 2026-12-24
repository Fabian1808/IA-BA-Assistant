"""Backend FastAPI del asistente ETL.

Perfilado de archivos CSV/XLSX, generación de planes de limpieza mediante
reglas deterministas y ejecución con Polars. No usa modelos de lenguaje ni
recuperación semántica.
"""
from __future__ import annotations

import os
from datetime import timedelta
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from uuid import uuid4

from dotenv import load_dotenv

load_dotenv()

from fastapi import (  # noqa: E402
    Depends,
    FastAPI,
    File,
    Header,
    HTTPException,
    UploadFile,
)
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from pydantic import BaseModel, ConfigDict  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
import uvicorn  # noqa: E402

from auth import (  # noqa: E402
    ACCESS_TOKEN_EXPIRE_MINUTES,
    Token,
    UserLogin,
    UserRegister,
    authenticate_user,
    create_access_token,
    get_current_user,
    register_user,
)
from data_profiler import profile_data  # noqa: E402
from etl_core import execute_etl_plan  # noqa: E402
from etl_planner import generate_etl_plan, parse_etl_plan  # noqa: E402
from models import Base, DataFile, DataProfile, ETLPlan, Project, User  # noqa: E402


def _database_url() -> str:
    return os.getenv("DATABASE_URL", "sqlite:///./data/ai_ba.db")


def _make_engine(url: str):
    if url.startswith("sqlite:///"):
        db_path = Path(url.replace("sqlite:///", "", 1))
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return create_engine(url, connect_args={"check_same_thread": False})
    return create_engine(url, echo=False)


DATABASE_URL = _database_url()
engine = _make_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_MB", "25")) * 1024 * 1024
UPLOAD_ROOT = Path(os.getenv("UPLOAD_FOLDER", "backend/uploads"))
PROCESSED_ROOT = Path(os.getenv("PROCESSED_DATA_FOLDER", "backend/processed_data"))

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501"
    ).split(",")
    if origin.strip()
]

app = FastAPI(
    title="Asistente ETL de Datos",
    description="Perfilado, planificación y ejecución reproducible de ETL con reglas y Polars",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials="*" not in CORS_ORIGINS,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Authorization", "Content-Type"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ProjectCreate(BaseModel):
    project_name: str
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_name: str
    description: Optional[str]


def _token_response(user: User, username: str) -> dict:
    expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    token = create_access_token(
        data={"sub": user.username, "user_id": user.id}, expires_delta=expires
    )
    return {"access_token": token, "token_type": "bearer", "user_id": user.id}


@app.post("/register", response_model=Token)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    user = register_user(db, user_data)
    if not user:
        raise HTTPException(status_code=400, detail="Usuario o email ya existe")
    return _token_response(user, user_data.username)


@app.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, credentials.username, credentials.password)
    if not user:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    return _token_response(user, credentials.username)


def get_current_user_from_header(
    authorization: Optional[str] = Header(None), db: Session = Depends(get_db)
) -> User:
    if not authorization:
        raise HTTPException(status_code=401, detail="Falta cabecera Authorization")
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Esquema de autorización inválido")
    user = get_current_user(db, parts[1])
    if not user:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")
    return user


@app.post("/projects", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db),
):
    new_project = Project(
        user_id=current_user.id,
        project_name=project.project_name.strip(),
        description=project.description,
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project


@app.get("/projects", response_model=list[ProjectResponse])
def list_projects(
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db),
):
    return db.query(Project).filter(Project.user_id == current_user.id).all()


@app.post("/upload_file")
def upload_file(
    project_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db),
):
    project = (
        db.query(Project)
        .filter((Project.id == project_id) & (Project.user_id == current_user.id))
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")

    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Formato no soportado. Usa únicamente .csv o .xlsx",
        )

    content = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"El archivo supera el límite de {MAX_UPLOAD_BYTES // (1024 * 1024)} MB",
        )

    upload_dir = UPLOAD_ROOT / str(current_user.id) / str(project_id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}{extension}"
    file_path = upload_dir / stored_name
    file_path.write_bytes(content)

    data_file = DataFile(
        user_id=current_user.id,
        project_id=project_id,
        filename=stored_name,
        original_filename=original_name,
        file_path=str(file_path),
        file_type=extension.lstrip("."),
        file_size_bytes=len(content),
    )
    db.add(data_file)
    db.commit()
    db.refresh(data_file)

    profile = profile_data(str(file_path))
    if "error" not in profile:
        data_file.row_count = profile.get("sampled_rows")
        db.add(DataProfile(data_file_id=data_file.id, profile_json=profile))
        db.commit()

    return {
        "file_id": data_file.id,
        "filename": original_name,
        "upload_status": "success",
        "profile": profile,
    }


@app.post("/etl_plan/generate")
def generate_etl_plan_endpoint(
    file_id: int,
    plan_name: str = "Auto_Limpieza",
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db),
):
    data_file = (
        db.query(DataFile)
        .filter((DataFile.id == file_id) & (DataFile.user_id == current_user.id))
        .first()
    )
    if not data_file:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")

    profile = (
        db.query(DataProfile).filter(DataProfile.data_file_id == file_id).first()
    )
    if not profile:
        raise HTTPException(
            status_code=400,
            detail="No hay perfil para este archivo. Vuelve a subirlo.",
        )

    plan = generate_etl_plan(profile.profile_json, plan_name=plan_name)
    if "error" in plan:
        raise HTTPException(status_code=400, detail=plan["error"])

    etl_plan = ETLPlan(
        user_id=current_user.id,
        project_id=data_file.project_id,
        data_file_id=file_id,
        plan_name=plan_name,
        version=1,
        is_active=False,
        plan_json=plan,
    )
    db.add(etl_plan)
    db.commit()
    db.refresh(etl_plan)
    return {
        "plan_id": etl_plan.id,
        "plan": plan,
        "message": "Plan generado. Revísalo antes de ejecutarlo.",
    }


@app.post("/etl_plan/{plan_id}/execute")
def execute_etl_endpoint(
    plan_id: int,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db),
):
    plan = (
        db.query(ETLPlan)
        .filter((ETLPlan.id == plan_id) & (ETLPlan.user_id == current_user.id))
        .first()
    )
    if not plan:
        raise HTTPException(status_code=404, detail="Plan ETL no encontrado")
    data_file = db.query(DataFile).filter(DataFile.id == plan.data_file_id).first()
    if not data_file:
        raise HTTPException(status_code=404, detail="Archivo de origen no encontrado")

    output_dir = PROCESSED_ROOT / str(current_user.id) / str(plan.project_id)
    result = execute_etl_plan(data_file.file_path, plan.plan_json, str(output_dir))
    if not result.get("success"):
        raise HTTPException(
            status_code=400, detail=result.get("error", "Ejecución fallida")
        )

    plan.executed_count += 1
    plan.last_executed_at = datetime.now(timezone.utc)
    plan.output_parquet_path = result["output_parquet_path"]
    plan.is_active = True
    db.commit()
    return {
        "success": True,
        "plan_id": plan_id,
        "output_parquet_path": result["output_parquet_path"],
        "execution_log": result["execution_log"],
        "statistics": result["statistics"],
    }


@app.put("/etl_plan/{plan_id}")
def update_etl_plan(
    plan_id: int,
    updated_plan: dict,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db),
):
    original_plan = (
        db.query(ETLPlan)
        .filter((ETLPlan.id == plan_id) & (ETLPlan.user_id == current_user.id))
        .first()
    )
    if not original_plan:
        raise HTTPException(status_code=404, detail="Plan ETL no encontrado")

    validation = parse_etl_plan(updated_plan)
    if not validation.get("valid"):
        raise HTTPException(status_code=400, detail=validation.get("error"))

    new_version = original_plan.version + 1
    new_plan = ETLPlan(
        user_id=current_user.id,
        project_id=original_plan.project_id,
        data_file_id=original_plan.data_file_id,
        plan_name=f"{original_plan.plan_name}_v{new_version}",
        version=new_version,
        is_active=True,
        plan_json=updated_plan,
    )
    old_plans = (
        db.query(ETLPlan)
        .filter(
            (ETLPlan.data_file_id == original_plan.data_file_id)
            & (ETLPlan.user_id == current_user.id)
        )
        .all()
    )
    for old_plan in old_plans:
        old_plan.is_active = False
    db.add(new_plan)
    db.commit()
    db.refresh(new_plan)
    return {
        "success": True,
        "plan_id": new_plan.id,
        "new_version": new_version,
        "message": f"Plan guardado como v{new_version}.",
        "plan": new_plan.plan_json,
    }


@app.get("/etl_plan/{plan_id}")
def get_etl_plan(
    plan_id: int,
    current_user: User = Depends(get_current_user_from_header),
    db: Session = Depends(get_db),
):
    plan = (
        db.query(ETLPlan)
        .filter((ETLPlan.id == plan_id) & (ETLPlan.user_id == current_user.id))
        .first()
    )
    if not plan:
        raise HTTPException(status_code=404, detail="Plan ETL no encontrado")
    return {
        "id": plan.id,
        "plan_name": plan.plan_name,
        "version": plan.version,
        "is_active": plan.is_active,
        "executed_count": plan.executed_count,
        "plan": plan.plan_json,
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "etl-data-assistant-backend"}


if __name__ == "__main__":
    port = int(os.getenv("BACKEND_PORT", "8000"))
    host = os.getenv("BACKEND_HOST", "127.0.0.1")
    uvicorn.run("main:app", host=host, port=port, reload=False)
