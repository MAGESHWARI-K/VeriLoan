"""Shared SQLite SQLAlchemy engine and table definitions for ClearFile."""
from pathlib import Path
from sqlalchemy import (
    create_engine, MetaData, Table, Column, String, Text, Integer,
    DateTime, func, Index
)
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_PATH = DATA_DIR / "clearfile.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# check_same_thread=False allows FastAPI request handlers and worker threads
# to use independent SQLite connections safely. SQLite still serializes writes.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
metadata = MetaData()

applications = Table(
    "applications", metadata,
    Column("application_id", String(80), primary_key=True),
    Column("created_at", DateTime, server_default=func.now()),
    Column("updated_at", DateTime, server_default=func.now(), onupdate=func.now()),
    Column("documents", Text), Column("extracted", Text), Column("findings", Text),
    Column("anomalies", Text), Column("memo", Text),
    Column("review_status", String(50), nullable=False, server_default="Pending review"),
    Column("review_notes", Text),
)

workflow_runs = Table(
    "workflow_runs", metadata,
    Column("run_id", String(36), primary_key=True),
    Column("app_id", String(80), index=True), Column("status", String(40)),
    Column("state_json", Text),
    Column("updated_at", DateTime, server_default=func.now(), onupdate=func.now()),
)

workflow_jobs = Table(
    "workflow_jobs", metadata,
    Column("job_id", String(36), primary_key=True),
    Column("application_id", String(80), index=True),
    Column("status", String(30), index=True),
    Column("attempts", Integer, nullable=False, server_default="0"),
    Column("result_json", Text), Column("error_message", String(300)),
    Column("created_at", DateTime, server_default=func.now()),
    Column("updated_at", DateTime, server_default=func.now(), onupdate=func.now()),
    Column("worker_id", String(160)),
)
Index("idx_workflow_jobs_status_created", workflow_jobs.c.status, workflow_jobs.c.created_at)

def init_database():
    """Create the local SQLite database and required tables if absent."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    metadata.create_all(engine)
