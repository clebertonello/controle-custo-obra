"""initial schema

Revision ID: 0907347c45ae
Revises: 
Create Date: 2026-02-01 11:44:56.796306

"""
from pathlib import Path
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0907347c45ae'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    sql_path = Path(__file__).resolve().parents[1] / "sql" / "001_schema.sql"
    ddl = sql_path.read_text(encoding="utf-8")
    op.execute(ddl)


def downgrade() -> None:
    op.execute("""
    DROP TABLE IF EXISTS cost_entries;
    DROP TABLE IF EXISTS vendors;
    DROP TABLE IF EXISTS categories;
    DROP TABLE IF EXISTS projects;
    DROP TABLE IF EXISTS users;
    """)