from fastapi import APIRouter
from app.pipeline.live_pipeline import LivePipeline
from app.schemas.video_schema import StartLiveRequest, StopLiveRequest

router = APIRouter(prefix="/api/ml/live", tags=["live"])
live_pipeline = LivePipeline()


@router.post("/start")
def start_live_monitoring(request: StartLiveRequest) -> dict:
    """Start real-time RTSP monitoring for a session."""
    live_pipeline.start(request.sessionId, request.rtspUrl, request.config)
    return {
        "status": "active",
        "sessionId": request.sessionId,
    }


@router.post("/stop")
def stop_live_monitoring(request: StopLiveRequest) -> dict:
    """Stop real-time RTSP monitoring for a session."""
    live_pipeline.stop(request.sessionId)
    return {
        "status": "stopped",
        "sessionId": request.sessionId,
    }
