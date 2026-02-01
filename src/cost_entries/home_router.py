from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.app.db import get_db
from src.app.schemas import CostEntryHomeRow
from src.cost_entries import service

router = APIRouter(prefix="/home", tags=["home"])


@router.get("/cost-entries", response_model=list[CostEntryHomeRow])
def home_cost_entries(
    user_id: uuid.UUID,
    limit: int = 100,
    offset: int = 0,
    project_id: Optional[uuid.UUID] = None,
    db: Session = Depends(get_db),
):
    rows = service.list_cost_entries_home(
        db,
        user_id=user_id,
        limit=limit,
        offset=offset,
        project_id=project_id,
    )
    return [CostEntryHomeRow(**r) for r in rows]
