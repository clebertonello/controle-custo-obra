# src/cost_entries/routers.py
from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.app.db import get_db
from src.app.schemas import CostEntryCreate, CostEntryOut, CostEntryUpdate
from . import service

router = APIRouter(prefix="/cost-entries", tags=["cost_entries"])


def _enrich_cost_entry(entry) -> dict:
    """Adiciona informações relacionadas ao lançamento de custo"""
    data = {
        'id': entry.id,
        'user_id': entry.user_id,
        'project_id': entry.project_id,
        'entry_date': entry.entry_date,
        'description': entry.description,
        'entry_type': entry.entry_type,
        'category_id': entry.category_id,
        'quantity': entry.quantity,
        'unit_price': entry.unit_price,
        'total_price': entry.total_price,
        'vendor_id': entry.vendor_id,
        'payment_method': entry.payment_method,
        'created_at': entry.created_at,
        'updated_at': entry.updated_at,
    }
    
    # Adicionar nome da categoria
    try:
        if hasattr(entry, 'category') and entry.category:
            data['category_name'] = entry.category.name
    except:
        pass
    
    # Adicionar nome do fornecedor
    try:
        if hasattr(entry, 'vendor') and entry.vendor:
            data['vendor_name'] = entry.vendor.name
    except:
        pass
    
    return data


@router.post("", response_model=CostEntryOut, status_code=201)
def create_cost_entry(payload: CostEntryCreate, db: Session = Depends(get_db)):
    try:
        entry = service.create_cost_entry(db, payload)
        db.commit()
        db.refresh(entry)
        return _enrich_cost_entry(entry)
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[CostEntryOut])
def list_cost_entries(
    user_id: uuid.UUID,
    project_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    entries = service.list_cost_entries(
        db,
        user_id=user_id,
        project_id=project_id,
        limit=limit,
        offset=offset,
    )
    return [_enrich_cost_entry(entry) for entry in entries]


@router.get("/{entry_id}", response_model=CostEntryOut)
def get_cost_entry(entry_id: uuid.UUID, db: Session = Depends(get_db)):
    entry = service.get_cost_entry(db, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Lançamento não encontrado")
    return _enrich_cost_entry(entry)


@router.patch("/{entry_id}", response_model=CostEntryOut)
def update_cost_entry(
    entry_id: uuid.UUID,
    payload: CostEntryUpdate,
    db: Session = Depends(get_db),
):
    try:
        user_id = getattr(payload, 'user_id', None)
        if not user_id:
            raise HTTPException(status_code=400, detail="user_id é obrigatório")
        
        entry = service.update_cost_entry(
            db,
            user_id=user_id,
            entry_id=entry_id,
            patch=payload,
        )
        db.commit()
        db.refresh(entry)
        return _enrich_cost_entry(entry)
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{entry_id}", status_code=204)
def delete_cost_entry(entry_id: uuid.UUID, db: Session = Depends(get_db)):
    service.delete_cost_entry(db, entry_id)
    return None