"""Emit PostgreSQL DDL for Supabase SQL Editor (no database connection)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.database import Base
from app.models.customer import Customer  # noqa: F401
from app.models.follow_up import FollowUp  # noqa: F401
from app.models.holding import Holding  # noqa: F401
from app.models.nav_history import NavHistory  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.user import Role, User  # noqa: F401


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "supabase_schema.sql"
    dialect = postgresql.dialect()
    tables = list(Base.metadata.sorted_tables)
    drops = [f'DROP TABLE IF EXISTS "{t.name}" CASCADE;' for t in reversed(tables)]
    creates = [str(CreateTable(t).compile(dialect=dialect)) + ";" for t in tables]
    header = (
        "-- shares-admin: app tables in schema public.\n"
        "-- Regenerate: cd backend && py -3 scripts/dump_schema_sql.py\n"
        "-- Data: set DATABASE_URL to Supabase (direct network, proxy bypass for *.supabase.co), then:\n"
        "--   py -3 -m app.seed\n"
        "\n"
    )
    out.write_text(header + "\n".join(drops) + "\n\n" + "\n\n".join(creates) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
