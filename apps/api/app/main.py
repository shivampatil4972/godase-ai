from contextlib import asynccontextmanager
import os
import uuid

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import Base, get_engine, get_session_factory
from app.core.logging import configure_logging, get_logger
from app.services.seed import bootstrap_system_data

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger("godase.api")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.validate_production_secrets()
    engine = get_engine()
    if engine.dialect.name == "sqlite" or settings.app_env.lower() != "production":
        Base.metadata.create_all(bind=engine)
    db = get_session_factory()()
    try:
        default_seed = "false" if settings.app_env.lower() == "production" else "true"
        seed_demo = os.environ.get("SEED_DEMO_RECORDS", default_seed).lower() == "true"
        bootstrap_system_data(db, seed_demo_samples=seed_demo)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="GODASE AI API",
        version="1.0.0",
        description="Intelligent Business Assistant Backend for Godase Consultancy Services (GCS)",
        docs_url=f"{settings.api_v1_prefix}/docs",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID", "X-Widget-Origin"],
    )

    @app.middleware("http")
    async def request_context_and_size_guard(request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = req_id

        content_length = request.headers.get("content-length")
        max_bytes = (settings.max_upload_size_mb + 2) * 1024 * 1024
        if content_length and content_length.isdigit() and int(content_length) > max_bytes:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request payload exceeds allowed size limit."},
            )

        response: Response = await call_next(request)
        response.headers["X-Request-ID"] = req_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
