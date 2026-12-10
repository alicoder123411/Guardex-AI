import math
from app.speed.pixel_calibration import PixelCalibration
from app.speed.speed_smoother import SpeedSmoother
from app.tracking.track_history import TrackHistory


class ObjectSpeedEstimator:
    """Estimates individual object speed (m/s) from calibrated track displacement over time."""

    def __init__(self, calibration: PixelCalibration, smoother: SpeedSmoother | None = None) -> None:
        self.calibration = calibration
        self.smoother = smoother or SpeedSmoother()

    def estimate_speed(self, track_id: int, history: TrackHistory) -> float | None:
        """Calculate speed in m/s between the earliest and latest points in recent history.

        Math: v = sqrt((X2 - X1)^2 + (Y2 - Y1)^2) / (t2 - t1)
        Returns None if calibration is missing or elapsed time is non-positive.
        """
        points = history.get(track_id)
        if len(points) < 2:
            return None

        p1, p2 = points[0], points[-1]
        dt = p2.timestamp - p1.timestamp
        if dt <= 0:
            return None

        w1 = self.calibration.pixel_to_world(p1.x, p1.y)
        w2 = self.calibration.pixel_to_world(p2.x, p2.y)
        if w1 is None or w2 is None:
            return None

        distance_m = math.hypot(w2[0] - w1[0], w2[1] - w1[1])
        raw_speed = distance_m / dt
        return self.smoother.update(track_id, raw_speed)
