import math
import cv2
import numpy as np
from app.segmentation.watershed import separate_with_watershed


class ObjectSeparator:
    """Selectively applies watershed segmentation only when touching objects are suspected."""

    def __init__(self, min_area: int = 400) -> None:
        self.min_area = min_area

    def _needs_separation(self, contour: np.ndarray, expected_area: float | None) -> bool:
        """Heuristic check for merged/touching objects: low solidity, elongated box, or oversized area."""
        area = float(cv2.contourArea(contour))
        if area < self.min_area * 1.5:
            return False

        hull = cv2.convexHull(contour)
        hull_area = float(cv2.contourArea(hull))
        solidity = area / hull_area if hull_area > 0 else 1.0

        _, _, w, h = cv2.boundingRect(contour)
        aspect = float(max(w, h)) / float(max(1, min(w, h)))

        if expected_area and expected_area > 0:
            expected_diameter = 2.0 * math.sqrt(expected_area / math.pi)
            # Do not split thin elongated bars/distractors narrower than 60% of reference fruit diameter
            if min(w, h) < expected_diameter * 0.60:
                return False
            if area < expected_area * 1.35:
                return False
            if area > expected_area * 1.55:
                return True

        if solidity < 0.86 or aspect > 1.45:
            return True
        return False

    def separate(
        self,
        image_bgr: np.ndarray,
        contours: list[np.ndarray],
        expected_area: float | None = None,
    ) -> list[np.ndarray]:
        """Return contours with touching clusters split via distance transform + watershed."""
        result: list[np.ndarray] = []
        h, w = image_bgr.shape[:2]

        min_dist = max(20, int(min(h, w) * 0.055))
        if expected_area and expected_area > 0:
            est_radius = math.sqrt(expected_area / math.pi)
            min_dist = max(12, int(est_radius * 0.9))

        for cnt in contours:
            if not self._needs_separation(cnt, expected_area):
                result.append(cnt)
                continue

            mask = np.zeros((h, w), dtype=np.uint8)
            cv2.drawContours(mask, [cnt], -1, 255, thickness=cv2.FILLED)
            split_cnts = separate_with_watershed(
                image_bgr,
                mask,
                min_distance_px=min_dist,
                min_area=self.min_area,
            )
            if split_cnts:
                result.extend(split_cnts)
            else:
                result.append(cnt)

        return result
