"""
Explicit schema initialization script for placement-intelligence-platform.

DOCUMENTED INVOCATION (strictly for brand-new, empty databases):
    # Option A: using environment variable
    $env:INIT_DB_DATABASE_URL="postgresql://user:pass@host:5432/fresh_empty_db"
    python scripts/init_db.py --confirm

    # Option B: using CLI flag
    python scripts/init_db.py --database-url "postgresql://user:pass@host:5432/fresh_empty_db" --confirm

SAFETY INVARIANTS:
1. This script is intended strictly for manual, controlled one-time bootstrapping of fresh databases.
2. It is NEVER called during normal application import or startup.
3. It requires an explicit confirmation flag (--confirm) to execute.
4. It requires an explicitly and separately configured target via INIT_DB_DATABASE_URL or --database-url.
5. It NEVER falls back to DATABASE_URL or TEST_DATABASE_URL.
6. It displays only a sanitized target destination (host, port, db name) without usernames, passwords, tokens, or query parameters.
7. It checks that the target database is clean and refuses to initialize if any application tables already exist.
"""

import argparse
import sys
import os

# Ensure project root is on sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from app.database import normalize_database_url, mask_database_url


load_dotenv()


def run_init_db(args=None):
    parser = argparse.ArgumentParser(
        description="Explicit schema bootstrap script. Requires --confirm to execute."
    )
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="Explicitly confirm intent to initialize database tables.",
    )
    parser.add_argument(
        "--database-url",
        type=str,
        default=None,
        help="Explicit target database URL. If omitted, uses INIT_DB_DATABASE_URL from environment.",
    )

    parsed_args = parser.parse_args(args)

    # Strictly require explicit target: --database-url or INIT_DB_DATABASE_URL.
    # NEVER fall back to DATABASE_URL or TEST_DATABASE_URL.
    target_url = parsed_args.database_url or os.getenv("INIT_DB_DATABASE_URL")
    if not target_url or not target_url.strip():
        print(
            "ERROR: Explicit bootstrap target not provided. "
            "Set INIT_DB_DATABASE_URL or pass --database-url. "
            "Fallback to DATABASE_URL or TEST_DATABASE_URL is strictly disallowed.",
            file=sys.stderr,
        )
        return 1

    normalized_url = normalize_database_url(target_url.strip())
    masked_target = mask_database_url(normalized_url)

    if not parsed_args.confirm:
        print("SAFETY WARNING: Database initialization was NOT executed.", file=sys.stderr)
        print(f"Target destination: {masked_target}", file=sys.stderr)
        print("To proceed with creating schema tables on the target, re-run with '--confirm'.", file=sys.stderr)
        return 1

    # Only when confirmed, inspect target to verify it is empty before initializing
    from sqlalchemy import create_engine, inspect
    from app.models import Base

    print(f"Checking target database: {masked_target}...")
    engine = create_engine(normalized_url, pool_pre_ping=True)
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    app_tables = set(Base.metadata.tables.keys())
    overlap = existing_tables.intersection(app_tables)

    if overlap:
        overlap_str = ", ".join(sorted(overlap))
        print(
            f"ERROR: Target database is NOT empty. Existing application tables detected: {overlap_str}. "
            "Initialization refused to prevent modifying an existing schema or live database.",
            file=sys.stderr,
        )
        return 1

    print(f"Target is clean of application tables. Initializing schema on target: {masked_target}...")
    Base.metadata.create_all(bind=engine)
    print("Schema tables successfully created.")
    return 0


if __name__ == "__main__":
    sys.exit(run_init_db())
