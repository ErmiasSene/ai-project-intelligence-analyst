"""SQLAlchemy database session and engine — MySQL-optimized."""
import time
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError
from tenacity import retry, stop_after_attempt, wait_fixed, retry_if_exception_type

from app.config import settings, logger

# MySQL-specific engine settings
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    pool_recycle=1800,          # recycle connections to avoid MySQL "gone away"
    connect_args={
        "charset": "utf8mb4",   # full Unicode support (emojis, non-Latin)
    },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@retry(
    stop=stop_after_attempt(10),
    wait=wait_fixed(3),
    retry=retry_if_exception_type(OperationalError),
    reraise=True,
)
def _wait_for_mysql():
    """Wait until MySQL is accepting connections."""
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    logger.info("MySQL connection OK")


def init_db():
    """Create all tables with retry (useful when MySQL is still booting)."""
    from app.database import models  # noqa: F401
    try:
        _wait_for_mysql()
    except Exception as e:
        logger.error(f"MySQL not reachable: {e}")
        raise
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")