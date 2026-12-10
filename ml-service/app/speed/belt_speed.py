from dataclasses import dataclass
from typing import Optional
from app.speed.pixel_calibration import PixelCalibration
from app.speed.speed_smoother import SpeedSmoother


@dataclass
class BeltSpeedResult:
    """Result of independent conveyor belt speed measurement."""

    speed_mps: Optional[float]
    status: str  # 'moving' | 'stopped' | 'unavailable'
    reason: Optional[str] = None


class BeltSpeedEstimator:
    """Estimates conveyor belt speed independently using optical flow in the belt ROI.

    Never averages object speeds to infer belt speed. Reports 'unavailable' when
    visual texture is insufficient or camera calibration is not configured.
    """

    def __init__(
        self,
        calibration: PixelCalibration,
        stop_threshold_mps: float = 0.02,
        smoother: SpeedSmoother | None = None,
    ) -> None:
        self.calibration = calibration
        self.stop_threshold_mps = stop_threshold_mps
        self.smoother = smoother or SpeedSmoother(window_size=30)

    def estimate_from_flow(
        self,
        mean_dx_px: Optional[float],
        mean_dy_px: Optional[float],
        dt_seconds: float,
        has_sufficient_texture: bool,
    ) -> BeltSpeedResult:
        """Convert optical flow displacement (pixels) over dt_seconds to m/s."""
        if not has_sufficient_texture or mean_dx_px is None or mean_dy_px is None:
            return BeltSpeedResult(
                speed_mps=None,
                status="unavailable",
                reason="Insufficient visual texture on conveyor belt surface.",
            )
        if dt_seconds <= 0:
            return BeltSpeedResult(speed_mps=None, status="unavailable", reason="Invalid frame delta time.")

        origin = self.calibration.pixel_to_world(0.0, 0.0)
        displaced = self.calibration.pixel_to_world(mean_dx_px, mean_dy_px)
        if origin is None or displaced is None:
            return BeltSpeedResult(
                speed_mps=None,
                status="unavailable",
                reason="Camera calibration is not configured.",
            )

        dx_m = displaced[0] - origin[0]
        dy_m = displaced[1] - origin[1]
        raw_speed = ((dx_m ** 2 + dy_m ** 2) ** 0.5) / dt_seconds
        smoothed = self.smoother.update("belt", raw_speed)

        if smoothed < self.stop_threshold_mps:
            return BeltSpeedResult(speed_mps=0.0, status="stopped")
        return BeltSpeedResult(speed_mps=smoothed, status="moving")
