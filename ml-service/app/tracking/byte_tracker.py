from dataclasses import dataclass
from typing import Optional
import numpy as np


@dataclass
class TrackedObject:
    """Represents a tracked object in the current frame."""

    track_id: int
    bbox: list[float]  # [x1, y1, x2, y2]
    confidence: float
    class_id: int
    label: str


class ByteTrackerWrapper:
    """Integration wrapper for Ultralytics' built-in ByteTrack tracker."""

    def __init__(self, tracker_config: str = "bytetrack.yaml") -> None:
        self.tracker_config = tracker_config

    def update(
        self,
        model,
        frame: np.ndarray,
        conf: float = 0.5,
        device: Optional[str] = None,
        imgsz: int = 960,
    ) -> list[TrackedObject]:
        """Run Ultralytics model.track(..., tracker=self.tracker_config, persist=True) on a frame."""
        if model is None:
            raise RuntimeError("YOLO model must be loaded before calling ByteTrackerWrapper.update().")

        resolved_device = None if (not device or device.lower() == "auto") else device
        results = model.track(
            source=frame,
            conf=conf,
            iou=0.45,
            imgsz=imgsz,
            device=resolved_device,
            tracker=self.tracker_config,
            persist=True,
            verbose=False,
        )

        tracked: list[TrackedObject] = []
        if not results:
            return tracked

        res = results[0]
        names = res.names or {}
        if res.boxes is None or res.boxes.id is None:
            return tracked

        boxes_xyxy = res.boxes.xyxy.tolist()
        confs = res.boxes.conf.tolist()
        cls_ids = res.boxes.cls.tolist()
        track_ids = res.boxes.id.tolist()

        for xyxy, score, cls_id, tid in zip(boxes_xyxy, confs, cls_ids, track_ids):
            cid = int(cls_id)
            tracked.append(
                TrackedObject(
                    track_id=int(tid),
                    bbox=[float(v) for v in xyxy],
                    confidence=float(score),
                    class_id=cid,
                    label=str(names.get(cid, f"class_{cid}")),
                )
            )
        return tracked
