from typing import Optional
import numpy as np


class BeltDetector:
    """Defines and extracts the conveyor belt Region of Interest (ROI)."""

    def __init__(self, roi_polygon: Optional[list[tuple[int, int]]] = None) -> None:
        self.roi_polygon = roi_polygon

    def extract_roi_mask(
        self,
        frame_shape: tuple[int, int, int],
        exclude_boxes: Optional[list[list[float]]] = None,
    ) -> np.ndarray:
        """Return a binary mask restricting optical flow to the exposed conveyor belt region."""
        import cv2

        height, width = frame_shape[:2]
        mask = np.zeros((height, width), dtype=np.uint8)
        if self.roi_polygon:
            pts = np.array(self.roi_polygon, dtype=np.int32)
            cv2.fillPoly(mask, [pts], 255)
        else:
            mask[:, :] = 255

        # Exclude detected object bounding boxes so optical flow measures only the belt surface
        if exclude_boxes:
            for bbox in exclude_boxes:
                x1, y1, x2, y2 = [int(round(v)) for v in bbox]
                x1 = max(0, min(width, x1))
                x2 = max(0, min(width, x2))
                y1 = max(0, min(height, y1))
                y2 = max(0, min(height, y2))
                if x2 > x1 and y2 > y1:
                    mask[y1:y2, x1:x2] = 0

        return mask
