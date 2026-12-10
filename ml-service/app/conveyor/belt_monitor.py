from typing import Optional
from app.conveyor.belt_detector import BeltDetector
from app.conveyor.optical_flow import OpticalFlowEstimator
from app.speed.belt_speed import BeltSpeedEstimator, BeltSpeedResult


class BeltMonitor:
    """Coordinates belt ROI masking, optical flow, and independent belt speed estimation."""

    def __init__(
        self,
        detector: BeltDetector,
        flow_estimator: OpticalFlowEstimator,
        speed_estimator: BeltSpeedEstimator,
    ) -> None:
        self.detector = detector
        self.flow_estimator = flow_estimator
        self.speed_estimator = speed_estimator

    def update(
        self,
        prev_gray,
        curr_gray,
        dt_seconds: float,
        exclude_boxes: Optional[list[list[float]]] = None,
    ) -> BeltSpeedResult:
        """Compute belt speed for the current frame pair."""
        mask = self.detector.extract_roi_mask(curr_gray.shape, exclude_boxes=exclude_boxes)
        dx, dy, has_texture = self.flow_estimator.compute_displacement(prev_gray, curr_gray, mask)
        return self.speed_estimator.estimate_from_flow(dx, dy, dt_seconds, has_texture)
