from dataclasses import dataclass
import math
import cv2
import numpy as np


@dataclass
class ShapeFeatures:
    """Geometric and moment-based shape descriptors for a candidate contour."""

    area: float
    perimeter: float
    aspect_ratio: float
    circularity: float
    solidity: float
    convexity: float
    hu_moments: np.ndarray


def extract_shape_features(contour: np.ndarray) -> ShapeFeatures:
    """Compute area, perimeter, aspect ratio, circularity, solidity, convexity, and Hu moments."""
    area = float(cv2.contourArea(contour))
    perimeter = float(cv2.arcLength(contour, closed=True))
    _, _, w, h = cv2.boundingRect(contour)

    aspect_ratio = float(min(w, h)) / float(max(w, h)) if max(w, h) > 0 else 0.0
    # Circularity: C = (4 * pi * Area) / (Perimeter^2)
    circularity = (4.0 * math.pi * area) / (perimeter ** 2) if perimeter > 0 else 0.0
    circularity = min(1.0, max(0.0, circularity))

    hull = cv2.convexHull(contour)
    hull_area = float(cv2.contourArea(hull))
    hull_perimeter = float(cv2.arcLength(hull, closed=True))

    solidity = area / hull_area if hull_area > 0 else 0.0
    convexity = hull_perimeter / perimeter if perimeter > 0 else 0.0

    moments = cv2.moments(contour)
    hu = cv2.HuMoments(moments).flatten()
    # Log-scale Hu moments for numerical stability
    hu_log = np.array(
        [-math.copysign(1.0, v) * math.log10(abs(v)) if v != 0 else 0.0 for v in hu],
        dtype=np.float32,
    )

    return ShapeFeatures(
        area=area,
        perimeter=perimeter,
        aspect_ratio=aspect_ratio,
        circularity=circularity,
        solidity=min(1.0, solidity),
        convexity=min(1.0, convexity),
        hu_moments=hu_log,
    )
