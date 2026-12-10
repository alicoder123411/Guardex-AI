from datetime import datetime, timezone
from app.schemas.metrics_schema import MonitoringMetrics, TrackedObjectMetric


def build_metrics_payload(
    session_id: str,
    total_objects: int = 0,
    average_object_speed_mps: float | None = None,
    belt_speed_mps: float | None = None,
    belt_status: str = "unavailable",
    tracked_objects: list[TrackedObjectMetric] | None = None,
) -> MonitoringMetrics:
    """Construct a standardized MonitoringMetrics payload."""
    return MonitoringMetrics(
        sessionId=session_id,
        totalObjects=total_objects,
        averageObjectSpeedMps=average_object_speed_mps,
        beltSpeedMps=belt_speed_mps,
        beltStatus=belt_status,
        trackedObjects=tracked_objects or [],
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
