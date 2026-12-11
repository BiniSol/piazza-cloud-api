from datetime import datetime, timezone, timedelta
import os
import tempfile
from pathlib import Path
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
test_directory = tempfile.TemporaryDirectory()
test_database = Path(test_directory.name) / "piazza_test.db"

os.environ["DATABASE_URL"] = f"sqlite:///{test_database.as_posix()}"
os.environ["JWT_SECRET_KEY"] = "piazza-testing-only-secret-key-2027"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"

import main
from database import Base, get_db
from main import app
from models import Topic



@pytest.fixture
def test_engine(tmp_path):
    database_path = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{database_path.as_posix()}",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.create_all(bind=engine)

    Session = sessionmaker(bind=engine)

    with Session() as db:
        db.add_all([
            Topic(name="Politics"),
            Topic(name="Health"),
            Topic(name="Sport"),
            Topic(name="Tech"),
        ])
        db.commit()

    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def test_session_factory(test_engine):
    return sessionmaker(bind=test_engine)


@pytest.fixture
def client(test_session_factory):
    def override_get_db():
        db = test_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def clock(monkeypatch):
    current_time = datetime(2027, 1, 1, 12, 0, tzinfo=timezone.utc)

    def get_time():
        return current_time

    def advance(**kwargs):
        nonlocal current_time
        current_time += timedelta(**kwargs)
        return current_time

    monkeypatch.setattr(main, "get_current_time", get_time)

    return advance