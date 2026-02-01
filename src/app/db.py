from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, Connection
from typing import Iterator
from .settings import settings

engine: Engine = create_engine(
    settings.sqlalchemy_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

def get_conn() -> Iterator[Connection]:
    with engine.connect() as conn:
        yield conn
