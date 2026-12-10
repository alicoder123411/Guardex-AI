from typing import Any, Optional
from pydantic import BaseModel, Field


class ProcessVideoRequest(BaseModel):
    """Request payload for initiating background video processing."""

    videoId: str = Field(..., description="UUID of the video record")
    sessionId: str = Field(..., description="UUID of the monitoring session")
    inputPath: str = Field(..., description="Absolute path to the original uploaded video")
    outputPath: str = Field(..., description="Absolute path for the annotated output video")
    options: dict[str, Any] = Field(default_factory=dict)


class ProcessVideoResponse(BaseModel):
    """Response returned when video processing is accepted."""

    accepted: bool
    videoId: str
    sessionId: str
    status: str
    message: Optional[str] = None


class StartLiveRequest(BaseModel):
    """Request payload for starting RTSP live monitoring."""

    sessionId: str = Field(..., description="UUID of the monitoring session")
    rtspUrl: str = Field(..., description="RTSP camera stream URL")
    config: dict[str, Any] = Field(default_factory=dict)


class StopLiveRequest(BaseModel):
    """Request payload for stopping RTSP live monitoring."""

    sessionId: Optional[str] = None
