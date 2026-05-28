from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy import inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = "sqlite:///./face_auth.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _migrate_legacy_schema()


def _migrate_legacy_schema() -> None:
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return

    existing = {column["name"] for column in inspector.get_columns("users")}
    migrations = {
        "passport_series": "ALTER TABLE users ADD COLUMN passport_series VARCHAR(32) NOT NULL DEFAULT ''",
        "login": "ALTER TABLE users ADD COLUMN login VARCHAR(80) NOT NULL DEFAULT ''",
        "password_hash": "ALTER TABLE users ADD COLUMN password_hash VARCHAR(255) NOT NULL DEFAULT ''",
        "face_template_path": "ALTER TABLE users ADD COLUMN face_template_path VARCHAR(255) NOT NULL DEFAULT ''",
        "face_registered": "ALTER TABLE users ADD COLUMN face_registered BOOLEAN NOT NULL DEFAULT 0",
        "photo_path": "ALTER TABLE users ADD COLUMN photo_path VARCHAR(255) NOT NULL DEFAULT ''",
        "encoding_path": "ALTER TABLE users ADD COLUMN encoding_path VARCHAR(255) NOT NULL DEFAULT ''",
    }
    with engine.begin() as connection:
        for column, statement in migrations.items():
            if column not in existing:
                connection.execute(text(statement))
