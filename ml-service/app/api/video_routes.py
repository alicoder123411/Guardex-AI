from fastapi import APIRouter, BackgroundTasks
from app.pipeline.video_pipeline import VideoPipeline
from app.schemas.video_schema import ProcessVideoRequest, ProcessVideoResponse

router = APIRouter(prefix="/api/ml", tags=["video"])
video_pipeline = VideoPipeline()


@router.post("/process-video", response_model=ProcessVideoResponse, status_code=202)
def process_video(request: ProcessVideoRequest, background_tasks: BackgroundTasks) -> ProcessVideoResponse:
    """Accept a video processing job and schedule it in the background."""
    background_tasks.add_task(video_pipeline.run, request)
    return ProcessVideoResponse(
        accepted=True,
        videoId=request.videoId,
        sessionId=request.sessionId,
        status="processing",
        message="Video processing scheduled.",
    )
