from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
import redis

from app.ai.providers import get_provider_diagnostics
from app.core.config import get_settings
from app.core.database import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "godase-ai-api"}


@router.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok = False
    dialect = "unknown"
    pgvector_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
        if db.bind is not None:
            dialect = db.bind.dialect.name
            if dialect == "postgresql":
                ext = db.execute(
                    text("SELECT extname FROM pg_extension WHERE extname = 'vector'")
                ).scalar()
                pgvector_ok = ext == "vector"
    except Exception:
        db_ok = False

    redis_ok = False
    r = None
    try:
        r = redis.from_url(settings.redis_url, socket_timeout=0.5)
        redis_ok = bool(r.ping())
    except Exception:
        redis_ok = False
    finally:
        if r is not None:
            try:
                r.close()
            except Exception:
                pass

    payload = {
        "status": "ready" if db_ok else "degraded",
        "database": {"connected": db_ok, "dialect": dialect, "pgvector": pgvector_ok},
        "redis": {"connected": redis_ok},
        "ai_provider": get_provider_diagnostics(db),
    }
    return JSONResponse(status_code=200 if db_ok else 503, content=payload)
