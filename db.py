"""
  Centralized SQLAlchemy setup:
  - Engine from DATABASE_URL env var (defaults to local SQLite file).
  - Safe session configuration (expire_on_commit=False, autoflush=False).
  - Thread-safe scoped_session + context-managed get_session() helper.
  - Includes shutdown_sessions() for app teardown.
  - Keeps DeclarativeBase for model base class (SQLAlchemy 2.x style).

  Usage:
    from db import Base, engine, Session, get_session

    # Creating tables in dev/tests (prefer Alembic for prod):
    # Base.metadata.create_all(engine)

    # Getting a session (context managed):
    # with get_session() as s:
    #     s.add(obj)
    #     ...
    #     # auto-commit on success, rollback on exception

    # In Flask app teardown:
    # from db import shutdown_sessions
    # @app.teardown_appcontext
    # def cleanup(_exc):
    #     shutdown_sessions()
  """
from __future__ import annotations
from config import DATABASE_URL
print("DATABASE_URL:",DATABASE_URL)

import os
from contextlib import contextmanager
from typing import Iterator, Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session, DeclarativeBase

# 1) Build database URL from env with a sensible default
# DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///project.db")

# 2) Create Engine
#    Add SQLite-specific connect_args for multithreaded environments if needed.
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    # Allows the same connection to be used across threads (common in web servers).
    # Only relevant for SQLite; other DBs ignore this.
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    echo=os.getenv("SQLALCHEMY_ECHO", "false").lower() in {
        "1", "true", "yes"},
    future=True,  # Use SQLAlchemy 2.x style
    connect_args=connect_args,
)

# 3) Session factory (thread-safe via scoped_session)
#    - expire_on_commit=False: keep attributes accessible after commit
#    - autoflush=False: flush explicitly or at commit time for clearer control
session_factory = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,  # explicit commits
    expire_on_commit=False,
    future=True,
)
Session = scoped_session(session_factory)

# 4) Declarative Base for models


class Base(DeclarativeBase):
    """Base class for ORM models."""
    pass

# 5) Session lifecycle helpers


@contextmanager
def get_session() -> Iterator[sessionmaker]:
    """
    Context-managed session that commits on success and rolls back on failure.

    Example:
        with get_session() as session:
            user = User(name="Alice")
            session.add(user)
            # commit happens automatically on successful exit
    """
    session = Session()  # thread-local
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def shutdown_sessions() -> None:
    """
    Remove scoped sessions. Call this in app teardown (e.g., Flask teardown_appcontext)
    to ensure thread-local storage is cleared.
    """
    Session.remove()
