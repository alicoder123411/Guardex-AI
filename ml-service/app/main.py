import logging
from fastapi import FastAPI
from app.api.detection import router as detection_router
from app.api.health_routes import router as health_router
from app.config.settings import get_settings

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="Classical CV Object Detection Service",
    version="1.0.0",
    description="Reference-based classical computer vision service for detecting and counting apples and oranges without deep learning.",
)

app.include_router(health_router)
app.include_router(detection_router)
