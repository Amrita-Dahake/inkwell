from pathlib import Path
import json
import sqlite3

from sqlalchemy import func, select, inspect
from sqlalchemy.schema import CreateSchema

from app.db import Base, engine
from app.models import FormattingProfile

SCHEMA = Path(__file__).parents[2] / "database" / "schema.sql"


def setup():
    """Create missing tables and load formatting guidance on either database."""
    schema = Base.metadata.schema
    with engine.begin() as con:
        if schema:
            con.execute(CreateSchema(schema, if_not_exists=True))
        inspector = inspect(con)
        if inspector.has_table("users", schema=schema) and "session_version" not in {c["name"] for c in inspector.get_columns("users", schema=schema)}:
            raise RuntimeError("Old database detected. V3 needs a fresh database. Keep the old database as backup.")
        Base.metadata.create_all(con)
        if not con.scalar(select(func.count()).select_from(FormattingProfile)):
            # Load the original SQLite seed in memory and insert typed values via SQLAlchemy.
            with sqlite3.connect(":memory:") as seed:
                seed.row_factory = sqlite3.Row
                seed.executescript(SCHEMA.read_text(encoding="utf-8"))
                rows = [dict(row) for row in seed.execute("SELECT * FROM formatting_profiles")]
            for row in rows:
                row.pop("profile_id")
                row["new_page_per_chapter"] = bool(row["new_page_per_chapter"])
                row["page_numbers"] = bool(row["page_numbers"])
                row["guidance"] = json.loads(row["guidance"])
            con.execute(FormattingProfile.__table__.insert(), rows)
