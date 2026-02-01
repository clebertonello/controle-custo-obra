# src/auth/service.py
from __future__ import annotations

import hashlib
import jwt
from datetime import datetime, timedelta
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.app.models import User
from src.app.schemas import UserCreate

# Configurar chave secreta (mover para settings depois)
SECRET_KEY = "sua-chave-secreta-super-segura-aqui"
ALGORITHM = "HS256"


def _hash_password(password: str) -> str:
    # MVP: hashing simples. Depois trocar por argon2/bcrypt.
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _generate_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=24)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def authenticate_user(db: Session, email: str, password: str) -> tuple[User, str]:
    user = db.execute(select(User).where(User.email == email.lower())).scalar_one_or_none()
    
    if not user:
        raise ValueError("usuário não encontrado")
    
    password_hash = _hash_password(password)
    if user.password_hash != password_hash:
        raise ValueError("senha incorreta")
    
    token = _generate_token(str(user.id))
    return user, token


def create_user(db: Session, data: UserCreate) -> User:
    exists = db.execute(select(User).where(User.email == data.email)).scalar_one_or_none()
    if exists:
        raise ValueError("email já cadastrado")

    user = User(
        email=str(data.email).lower(),
        password_hash=_hash_password(data.password),
        name=data.name,
    )
    db.add(user)
    db.flush()  # garante id
    return user


def list_users(db: Session, limit: int = 50, offset: int = 0) -> list[User]:
    q = select(User).order_by(User.created_at.desc()).limit(limit).offset(offset)
    return list(db.execute(q).scalars().all())


def get_user(db: Session, user_id) -> User | None:
    return db.get(User, user_id)
