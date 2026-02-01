from fastapi import FastAPI, Depends
from sqlalchemy.engine import Connection
from sqlalchemy import text
from .db import get_conn

app = FastAPI(title="Controle de custos - Obra")

@app.get("/health/db")
def health_db(conn: Connection = Depends(get_conn)):
    conn.execute(text("SELECT 1"))
    return {"ok": True}
