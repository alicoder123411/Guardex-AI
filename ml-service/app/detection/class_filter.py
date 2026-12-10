from typing import Iterable
from app.detection.yolo_detector import Detection


class ClassFilter:
    """Filters YOLO detections to relevant conveyor-belt object classes."""

    def __init__(self, allowed_classes: Iterable[str] | None = None, min_confidence: float = 0.0) -> None:
        self.allowed_classes = {c.lower() for c in allowed_classes} if allowed_classes else None
        self.min_confidence = min_confidence

    def filter(self, detections: list[Detection]) -> list[Detection]:
        """Return detections matching configured class names and confidence threshold."""
        return [
            d
            for d in detections
            if d.confidence >= self.min_confidence
            and (self.allowed_classes is None or d.label.lower() in self.allowed_classes)
        ]
