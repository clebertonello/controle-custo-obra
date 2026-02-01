# src/auth/routers.py
from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from src.app.db import get_db
from src.app.schemas import UserCreate, UserOut
from . import service


class LoginRequest(BaseModel):
    email: str
    password: str


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        user, token = service.authenticate_user(db, payload.email, payload.password)
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": str(user.id)
        }
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    try:
        user = service.create_user(db, payload)
        return user
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/get_user", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), limit: int = 50, offset: int = 0):
    return service.list_users(db, limit=limit, offset=offset)


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: uuid.UUID, db: Session = Depends(get_db)):
    user = service.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user não encontrado")
    return user
