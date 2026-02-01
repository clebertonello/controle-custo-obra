# src/projects/service.py
from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.app.models import Project
from src.app.schemas import ProjectCreate, ProjectUpdate


def create_project(db: Session, data: ProjectCreate) -> Project:
    project = Project(**data.model_dump())
    db.add(project)
    db.flush()
    return project


def list_projects(db: Session, user_id: uuid.UUID, limit: int = 50, offset: int = 0) -> list[Project]:
    q = (
        select(Project)
        .where(Project.user_id == user_id)
        .order_by(Project.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.execute(q).scalars().all())


def get_project(db: Session, project_id: uuid.UUID) -> Project | None:
    return db.get(Project, project_id)


def update_project(db: Session, project: Project, patch: ProjectUpdate) -> Project:
    data = patch.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(project, k, v)
    db.add(project)
    db.flush()
    return project


def delete_project(db: Session, project: Project) -> None:
    db.delete(project)
