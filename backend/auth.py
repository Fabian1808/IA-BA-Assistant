"""Autenticación JWT y gestión de contraseñas.

La aplicación exige una clave secreta explícita en la variable de entorno
``SECRET_KEY``. No se usa ninguna clave por defecto.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from dotenv import load_dotenv
from fastapi import HTTPException
from jose import JWTError, jwt
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from models import User

load_dotenv()

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))


def _get_secret_key() -> str:
    value = os.getenv("SECRET_KEY", "").strip()
    if len(value) < 32:
        raise RuntimeError(
            "SECRET_KEY no está definida o es demasiado corta (mínimo 32 caracteres). "
            "Copia .env.example a .env y genera una con: "
            "python -c \"import secrets; print(secrets.token_urlsafe(48))\""
        )
    return value


class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None


class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: Optional[str] = Field(default=None, max_length=255)


class UserLogin(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica una contraseña contra su hash bcrypt."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


def get_password_hash(password: str) -> str:
    """Genera un hash bcrypt para la contraseña."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Crea un token JWT firmado con ``SECRET_KEY``."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, _get_secret_key(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> Optional[TokenData]:
    """Decodifica y valida un JWT."""
    try:
        payload = jwt.decode(token, _get_secret_key(), algorithms=[ALGORITHM])
        username: Optional[str] = payload.get("sub")
        user_id: Optional[int] = payload.get("user_id")
        if username is None or user_id is None:
            return None
        return TokenData(username=username, user_id=user_id)
    except JWTError:
        return None


def register_user(db: Session, user_data: UserRegister) -> Optional[User]:
    """Registra un usuario si el nombre de usuario y el email son únicos."""
    existing_user = (
        db.query(User)
        .filter(
            (User.username == user_data.username) | (User.email == str(user_data.email))
        )
        .first()
    )
    if existing_user:
        return None

    new_user = User(
        username=user_data.username,
        email=str(user_data.email),
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Autentica usuario y contraseña."""
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def get_current_user(db: Session, token: str) -> Optional[User]:
    """Obtiene el usuario asociado a un JWT válido."""
    token_data = decode_access_token(token)
    if token_data is None:
        return None
    return db.query(User).filter(User.id == token_data.user_id).first()
