# src/projects/routers.py
from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from src.app.db import get_db
from src.app.schemas import ProjectCreate, ProjectOut, ProjectUpdate
from . import service

router = APIRouter(prefix="/projects", tags=["projects"])


class ListProjectsRequest(BaseModel):
    user_id: uuid.UUID


@router.post("", response_model=ProjectOut, status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    return service.create_project(db, payload)


@router.post("/list", response_model=list[ProjectOut])
def list_projects(
    payload: ListProjectsRequest,
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    return service.list_projects(db, user_id=payload.user_id, limit=limit, offset=offset)


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: uuid.UUID, db: Session = Depends(get_db)):
    project = service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="projeto não encontrado")
    return project


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    db: Session = Depends(get_db)
):
    project = service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="projeto não encontrado")
    return service.update_project(db, project, payload)


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: uuid.UUID, db: Session = Depends(get_db)):
    project = service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="projeto não encontrado")
    service.delete_project(db, project)
    return None
