import logging
from fastapi import FastAPI
from app.api.health_routes import router as health_router
from app.api.video_routes import router as video_router
from app.api.live_routes import router as live_router
from app.config.settings import get_settings

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="ConveyorAI ML Service",
    version="0.1.0",
    description="Computer Vision service for conveyor object detection, tracking, counting, and speed estimation.",
)

app.include_router(health_router)
app.include_router(video_router)
app.include_router(live_router)
