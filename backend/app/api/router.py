"""Top-level API router. Feature endpoints are added here by their own tasks."""
from fastapi import APIRouter

api_router = APIRouter(prefix="/api")


@api_router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
