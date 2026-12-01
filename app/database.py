import os
from urllib.parse import urlparse, urlunparse
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()


def normalize_database_url(url: str | None) -> str | None:
    """
    Normalize database URL scheme for SQLAlchemy compatibility.
    Converts legacy or cloud-provided 'postgres://' prefixes to 'postgresql://'.
    Leaves other URLs and local configurations untouched.
    """
    if not url:
        return url
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    return url


def mask_database_url(url: str | None) -> str:
    """
    Return a safe representation of the database URL with credentials masked.
    Does not expose usernames, passwords, tokens, or query parameters.
    """
    if not url:
        return "<not set>"
    try:
        parsed = urlparse(url)
        if not parsed.scheme:
            return "<invalid url>"
        netloc = parsed.hostname or ""
        if parsed.port:
            netloc = f"{netloc}:{parsed.port}"
        if parsed.username or parsed.password:
            netloc = f"***@{netloc}" if netloc else "***"
        return urlunparse((parsed.scheme, netloc, parsed.path, "", "", ""))
    except Exception:
        return "<unparseable url>"


# Fetch the database URL we defined in .env
RAW_DATABASE_URL = os.getenv("DATABASE_URL")
SQLALCHEMY_DATABASE_URL = normalize_database_url(RAW_DATABASE_URL)

# Create the SQLAlchemy engine with connection health pre-ping
if SQLALCHEMY_DATABASE_URL:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
    )
else:
    engine = None

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Dependency to get the database session in our routes
def get_db():
    if engine is None or not SQLALCHEMY_DATABASE_URL:
        raise RuntimeError(
            "Database is not configured. DATABASE_URL environment variable is missing or empty."
        )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
