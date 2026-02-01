# src/app/main.py
from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Depends

from src.app.db import get_db
from src.auth.routers import router as users_router
from src.projects.routers import router as projects_router
from src.categories.routers import router as categories_router
from src.cost_entries.routers import router as cost_entries_router
from src.cost_entries.home_router import router as home_router

app = FastAPI(title="Controle de custos - Obra")

app.include_router(users_router)
app.include_router(projects_router)
app.include_router(categories_router)
app.include_router(cost_entries_router)
app.include_router(home_router)

@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"ok": True}
