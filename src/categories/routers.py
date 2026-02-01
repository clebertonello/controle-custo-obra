# src/categories/routers.py
from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.app.db import get_db
from src.app.schemas import CategoryCreate, CategoryOut, CategoryUpdate
from . import service

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("", response_model=CategoryOut, status_code=201)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    try:
        return service.create_category(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("", response_model=list[CategoryOut])
def list_categories(user_id: uuid.UUID, db: Session = Depends(get_db)):
    return service.list_categories(db, user_id=user_id)


@router.get("/{category_id}", response_model=CategoryOut)
def get_category(category_id: uuid.UUID, db: Session = Depends(get_db)):
    cat = service.get_category(db, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="categoria não encontrada")
    return cat


@router.patch("/{category_id}", response_model=CategoryOut)
def update_category(category_id: uuid.UUID, payload: CategoryUpdate, db: Session = Depends(get_db)):
    cat = service.get_category(db, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="categoria não encontrada")
    return service.update_category(db, cat, payload)


@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: uuid.UUID, db: Session = Depends(get_db)):
    cat = service.get_category(db, category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="categoria não encontrada")
    service.delete_category(db, cat)
    return None
