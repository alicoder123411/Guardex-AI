import math
from typing import Any, Optional
import cv2
import numpy as np
from app.config.settings import get_settings
from app.conveyor.belt_detector import BeltDetector
from app.conveyor.belt_monitor import BeltMonitor
from app.conveyor.optical_flow import OpticalFlowEstimator
from app.counting.counting_line import CountingLine
from app.counting.counting_manager import CountingManager
from app.detection.yolo_detector import YoloDetector
from app.speed.belt_speed import BeltSpeedEstimator
from app.speed.object_speed import ObjectSpeedEstimator
from app.speed.pixel_calibration import PixelCalibration
from app.tracking.byte_tracker import ByteTrackerWrapper
from app.tracking.track_history import TrackHistory
from app.tracking.track_manager import TrackManager
from app.utils.visualization import draw_counting_line, draw_hud_overlay, draw_tracked_object


class FrameProcessor:
    """Shared single-frame computer vision processing pipeline for both video and live modes."""

    def __init__(self, options: Optional[dict[str, Any]] = None) -> None:
        opts = options or {}
        settings = get_settings()

        self.detector = YoloDetector(
            model_path=opts.get("modelPath") or settings.yolo_model_path,
            confidence_threshold=opts.get("confidenceThreshold", settings.confidence_threshold),
            device=opts.get("device") or settings.device,
        )
        self.detector.load_model()

        self.tracker = ByteTrackerWrapper()
        self.track_manager = TrackManager()
        self.track_history = TrackHistory()

        pixels_per_meter = float(opts.get("pixelsPerMeter", 100.0))
        self.calibration = PixelCalibration(pixels_per_meter=pixels_per_meter)
        self.object_speed_estimator = ObjectSpeedEstimator(self.calibration)

        self.belt_monitor = BeltMonitor(
            detector=BeltDetector(roi_polygon=opts.get("beltRoiPolygon")),
            flow_estimator=OpticalFlowEstimator(method=opts.get("opticalFlowMethod", "raft")),
            speed_estimator=BeltSpeedEstimator(self.calibration),
        )

        self._counting_line_cfg = opts.get("countingLine")
        self._counting_mode = opts.get("countingMode", "unique_id")
        self._imgsz = int(opts.get("imgsz", settings.yolo_imgsz))
        self._min_displacement_px = float(opts.get("minDisplacementPx", 25.0))
        self.counting_manager: Optional[CountingManager] = None
        self._prev_gray: Optional[np.ndarray] = None
        self._prev_timestamp: Optional[float] = None
        self.object_speeds: dict[int, float] = {}

    def _ensure_counting_line(self, width: int, height: int) -> CountingManager:
        """Lazily initialize the virtual counting line at the horizontal midpoint if not configured."""
        if self.counting_manager is None:
            if self._counting_line_cfg:
                start = tuple(self._counting_line_cfg["start"])
                end = tuple(self._counting_line_cfg["end"])
            else:
                mid_x = width / 2.0
                start = (mid_x, 0.0)
                end = (mid_x, float(height))
            self.counting_manager = CountingManager(
                CountingLine(start=start, end=end),
                mode=self._counting_mode,
            )
        return self.counting_manager

    def process_frame(self, frame: np.ndarray, timestamp: float, frame_index: int) -> dict[str, Any]:
        """Process a single BGR frame through tracking, counting, speed, and annotation."""
        height, width = frame.shape[:2]
        counting_manager = self._ensure_counting_line(width, height)

        tracked_objects = self.tracker.update(
            self.detector.model,
            frame,
            conf=self.detector.confidence_threshold,
            device=self.detector.device,
            imgsz=self._imgsz,
        )
        self.track_manager.update_tracks(tracked_objects)

        curr_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        belt_speed_mps: Optional[float] = None
        belt_status = "unavailable"
        if self._prev_gray is not None and self._prev_timestamp is not None:
            dt = timestamp - self._prev_timestamp
            if dt > 0:
                exclude_boxes = [obj.bbox for obj in tracked_objects]
                belt_res = self.belt_monitor.update(self._prev_gray, curr_gray, dt, exclude_boxes=exclude_boxes)
                belt_speed_mps = belt_res.speed_mps
                belt_status = belt_res.status
        self._prev_gray = curr_gray
        self._prev_timestamp = timestamp

        annotated = frame.copy()
        if self._counting_mode == "line_crossing":
            line = counting_manager.counter.line
            draw_counting_line(
                annotated,
                (int(line.start[0]), int(line.start[1])),
                (int(line.end[0]), int(line.end[1])),
            )

        frame_object_metrics: list[dict[str, Any]] = []
        frame_speeds: list[float] = []
        for obj in tracked_objects:
            x1, y1, x2, y2 = obj.bbox
            cx = (x1 + x2) / 2.0
            cy = (y1 + y2) / 2.0

            self.track_history.append(obj.track_id, cx, cy, timestamp, frame_index)

            points = self.track_history.get(obj.track_id)
            moved_px = (
                math.hypot(points[-1].x - points[0].x, points[-1].y - points[0].y)
                if len(points) >= 2
                else 0.0
            )
            if self._counting_mode != "unique_id" or moved_px >= self._min_displacement_px:
                counting_manager.process_position(obj.track_id, (cx, cy))

            speed_mps = self.object_speed_estimator.estimate_speed(obj.track_id, self.track_history)
            if speed_mps is not None:
                self.object_speeds[obj.track_id] = speed_mps
                frame_speeds.append(speed_mps)

            is_counted = obj.track_id in counting_manager.counter.counted_track_ids
            draw_tracked_object(annotated, obj.bbox, obj.track_id, obj.label, speed_mps, is_counted)
            frame_object_metrics.append(
                {
                    "trackId": obj.track_id,
                    "label": obj.label,
                    "confidence": round(obj.confidence, 4),
                    "speedMps": round(speed_mps, 3) if speed_mps is not None else None,
                    "counted": is_counted,
                    "bbox": [round(v, 2) for v in obj.bbox],
                }
            )

        draw_hud_overlay(annotated, counting_manager.total_counted, belt_speed_mps, belt_status)

        avg_obj_speed = sum(frame_speeds) / len(frame_speeds) if frame_speeds else None
        return {
            "annotatedFrame": annotated,
            "totalObjects": counting_manager.total_counted,
            "averageObjectSpeedMps": round(avg_obj_speed, 3) if avg_obj_speed is not None else None,
            "beltSpeedMps": round(belt_speed_mps, 3) if belt_speed_mps is not None else None,
            "beltStatus": belt_status,
            "trackedObjects": frame_object_metrics,
        }
