from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

try:
    from app.config import get_settings
except ModuleNotFoundError:
    from config import get_settings

Base = declarative_base()


@lru_cache
def _engine():
    settings = get_settings()
    return create_engine(settings.database_url, pool_pre_ping=True)


@lru_cache
def _session_local():
    return sessionmaker(autocommit=False, autoflush=False, bind=_engine())


def init_db() -> None:
    # Simple bootstrap: create schema if it does not exist.
    Base.metadata.create_all(bind=_engine())


def get_db() -> Generator[Session, None, None]:
    db = _session_local()()
    try:
        yield db
    finally:
        db.close()
