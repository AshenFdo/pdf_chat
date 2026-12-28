from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings
from app.logger import logger

# Base class for SQLAlchemy models
class Base(DeclarativeBase):
    pass

def make_engine(url:str) -> create_engine:
    """Create a SQLALchemy engine for SQLite"""

    engine = create_engine(url, echo=False, future=True)
    logger.info(f"SQLite engine created for {url}")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    return engine


engine = make_engine(settings.sqlite_url)
SessionLocal = sessionmaker(bind=engine)


def get_db():
    with SessionLocal() as session:
        yield session


