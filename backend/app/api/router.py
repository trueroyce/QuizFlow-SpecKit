"""Top-level API router."""
from fastapi import APIRouter

from app.api import google, member, teacher

api_router = APIRouter(prefix="/api")
api_router.include_router(teacher.router)
api_router.include_router(google.router)
api_router.include_router(member.router)


@api_router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
