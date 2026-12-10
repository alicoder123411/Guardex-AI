from fastapi import APIRouter
from app.config.model_config import verify_model_file
from app.config.settings import get_settings

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check() -> dict:
    """Return service health and configured YOLO model availability."""
    settings = get_settings()
    model_exists, resolved_path = verify_model_file(settings.yolo_model_path)
    return {
        "status": "ok",
        "service": "conveyor-ai-ml-service",
        "modelConfigured": settings.yolo_model_path,
        "modelAvailable": model_exists,
        "modelResolvedPath": str(resolved_path),
    }
