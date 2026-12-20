import os
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

API_ROOT = Path(__file__).resolve().parents[1] / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

# Configure isolated test DB if TEST_DATABASE_URL is not overridden with Postgres
DEFAULT_TEST_DB = f"sqlite:///{(API_ROOT / 'test_suite.db').as_posix()}"
os.environ.setdefault("DATABASE_URL", os.environ.get("TEST_DATABASE_URL", DEFAULT_TEST_DB))
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("AI_PROVIDER", "local_grounded")
os.environ.setdefault("SEED_DEMO_RECORDS", "true")

from app.core.config import get_settings  # noqa: E402
from app.core.database import Base, get_engine, get_session_factory, reset_engine  # noqa: E402
from app.core.rate_limiter import rate_limiter  # noqa: E402
from app.main import create_app  # noqa: E402
from app.services.seed import bootstrap_system_data  # noqa: E402


@pytest.fixture(scope="session")
def test_app():
    get_settings.cache_clear()
    reset_engine()
    engine = get_engine()
    if str(engine.url).startswith("sqlite"):
        db_file = Path(str(engine.url).replace("sqlite:///", ""))
        if db_file.exists():
            db_file.unlink()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = get_session_factory()()
    try:
        bootstrap_system_data(db, seed_demo_samples=True)
    finally:
        db.close()
    app = create_app()
    yield app
    reset_engine()


@pytest.fixture
def client(test_app):
    rate_limiter.reset_memory()
    with TestClient(test_app) as c:
        yield c


@pytest.fixture
def db_session(test_app):
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()
