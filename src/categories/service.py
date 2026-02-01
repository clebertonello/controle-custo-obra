# src/categories/service.py
from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.app.models import Category
from src.app.schemas import CategoryCreate, CategoryUpdate


def create_category(db: Session, data: CategoryCreate) -> Category:
    # unicidade por (user_id, name)
    exists = db.execute(
        select(Category).where(Category.user_id == data.user_id, Category.name == data.name)
    ).scalar_one_or_none()
    if exists:
        raise ValueError("categoria já existe para este usuário")

    cat = Category(**data.model_dump())
    db.add(cat)
    db.flush()
    return cat


def list_categories(db: Session, user_id: uuid.UUID) -> list[Category]:
    q = select(Category).where(Category.user_id == user_id).order_by(Category.sort_order.asc(), Category.name.asc())
    return list(db.execute(q).scalars().all())


def get_category(db: Session, category_id: uuid.UUID) -> Category | None:
    return db.get(Category, category_id)


def update_category(db: Session, category: Category, patch: CategoryUpdate) -> Category:
    data = patch.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(category, k, v)
    db.add(category)
    db.flush()
    return category


def delete_category(db: Session, category: Category) -> None:
    db.delete(category)
