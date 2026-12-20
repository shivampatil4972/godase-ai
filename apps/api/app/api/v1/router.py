from fastapi import APIRouter

from app.api.v1 import admin, chat, config, feedback, handoff, health, leads

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(config.router)
api_router.include_router(chat.router)
api_router.include_router(leads.router)
api_router.include_router(handoff.router)
api_router.include_router(feedback.router)
api_router.include_router(admin.router)
