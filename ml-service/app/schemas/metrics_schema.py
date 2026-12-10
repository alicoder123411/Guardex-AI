from typing import Optional
from pydantic import BaseModel, Field


class TrackedObjectMetric(BaseModel):
    """Telemetry for a single tracked object."""

    trackId: int
    label: str
    confidence: float
    speedMps: Optional[float] = None
    counted: bool = False
    bbox: list[float] = Field(default_factory=list, description="[x1, y1, x2, y2]")


class MonitoringMetrics(BaseModel):
    """Aggregated conveyor monitoring metrics for a frame or session."""

    sessionId: str
    totalObjects: int = 0
    averageObjectSpeedMps: Optional[float] = None
    beltSpeedMps: Optional[float] = None
    beltStatus: str = "unavailable"
    trackedObjects: list[TrackedObjectMetric] = Field(default_factory=list)
    timestamp: str
