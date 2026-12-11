from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check() -> dict:
    """Return service health and classical CV pipeline readiness."""
    return {
        "status": "ok",
        "service": "classical-cv-detection-service",
        "mode": "classical-cv",
        "pretrainedModelsUsed": False,
    }
