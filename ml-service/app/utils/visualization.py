from typing import Optional
import cv2
import numpy as np


def draw_counting_line(
    frame: np.ndarray,
    start: tuple[int, int],
    end: tuple[int, int],
    color: tuple[int, int, int] = (0, 255, 255),
    thickness: int = 2,
) -> np.ndarray:
    """Draw the virtual counting line onto a BGR frame."""
    cv2.line(frame, start, end, color, thickness)
    return frame


def draw_tracked_object(
    frame: np.ndarray,
    bbox: list[float],
    track_id: int,
    label: str,
    speed_mps: Optional[float] = None,
    counted: bool = False,
) -> np.ndarray:
    """Draw bounding box, tracking ID, class label, and optional speed onto a BGR frame."""
    x1, y1, x2, y2 = [int(round(v)) for v in bbox]
    color = (52, 211, 153) if counted else (56, 189, 248)  # green if counted, sky-blue otherwise
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

    speed_str = f" {speed_mps:.2f}m/s" if speed_mps is not None else ""
    text = f"#{track_id} {label}{speed_str}"
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
    cv2.rectangle(frame, (x1, max(0, y1 - th - 8)), (x1 + tw + 8, y1), color, -1)
    cv2.putText(
        frame,
        text,
        (x1 + 4, max(th + 2, y1 - 4)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (15, 23, 42),
        1,
        cv2.LINE_AA,
    )
    return frame


def draw_hud_overlay(
    frame: np.ndarray,
    total_objects: int,
    belt_speed_mps: Optional[float],
    belt_status: str,
) -> np.ndarray:
    """Draw a compact telemetry HUD in the top-left corner of the frame."""
    belt_text = f"{belt_speed_mps:.2f} m/s ({belt_status})" if belt_speed_mps is not None else f"N/A ({belt_status})"
    cv2.rectangle(frame, (12, 12), (320, 74), (15, 23, 42), -1)
    cv2.putText(
        frame,
        f"Objects Counted: {total_objects}",
        (22, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (241, 245, 249),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        frame,
        f"Belt Speed: {belt_text}",
        (22, 62),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (52, 211, 153),
        1,
        cv2.LINE_AA,
    )
    return frame
