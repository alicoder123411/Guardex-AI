from dataclasses import dataclass
from typing import Optional
import numpy as np
from app.config.model_config import verify_model_file
from app.config.settings import get_settings


@dataclass
class Detection:
    """Normalized single-object detection output."""

    bbox: list[float]  # [x1, y1, x2, y2] in pixel coordinates
    confidence: float
    class_id: int
    label: str


class YoloDetector:
    """Configurable wrapper around Ultralytics YOLO for conveyor object detection."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        confidence_threshold: Optional[float] = None,
        device: Optional[str] = None,
    ) -> None:
        settings = get_settings()
        self.model_path = model_path or settings.yolo_model_path
        self.confidence_threshold = (
            confidence_threshold if confidence_threshold is not None else settings.confidence_threshold
        )
        self.device = device or settings.device
        self.custom_classes = [
            c.strip() for c in settings.yolo_custom_classes.split(",") if c.strip()
        ]
        self._model = None

    @property
    def model(self):
        """Return the loaded Ultralytics YOLO model instance."""
        return self._model

    def load_model(self) -> None:
        """Load the configured YOLO model after verifying its file exists."""
        exists, resolved_path = verify_model_file(self.model_path)
        if not exists:
            raise FileNotFoundError(
                f"Configured YOLO model not found at '{resolved_path}'. "
                "Provide the exact model weights before running inference."
            )
        from ultralytics import YOLO

        self._model = YOLO(str(resolved_path))
        if self.custom_classes and hasattr(self._model, "set_classes"):
            self._model.set_classes(self.custom_classes)

    def _resolved_device(self) -> Optional[str]:
        if not self.device or self.device.lower() == "auto":
            return None
        return self.device

    def detect(self, frame: np.ndarray) -> list[Detection]:
        """Run object detection on a single BGR frame."""
        if self._model is None:
            raise RuntimeError("YOLO model is not loaded. Call load_model() first.")

        results = self._model.predict(
            source=frame,
            conf=self.confidence_threshold,
            device=self._resolved_device(),
            verbose=False,
        )
        detections: list[Detection] = []
        if not results:
            return detections

        res = results[0]
        names = res.names or {}
        if res.boxes is None:
            return detections

        for box in res.boxes:
            xyxy = box.xyxy[0].tolist()
            conf = float(box.conf[0].item())
            cls_id = int(box.cls[0].item())
            label = str(names.get(cls_id, f"class_{cls_id}"))
            detections.append(
                Detection(
                    bbox=[float(v) for v in xyxy],
                    confidence=conf,
                    class_id=cls_id,
                    label=label,
                )
            )
        return detections
