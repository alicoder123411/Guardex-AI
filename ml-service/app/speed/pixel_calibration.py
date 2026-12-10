from typing import Optional
import numpy as np


class PixelCalibration:
    """Converts image pixel coordinates to real-world ground-plane metres.

    Supports either a uniform scale factor or a 3x3 homography matrix for angled
    camera perspectives where one pixel does not represent a constant distance.
    """

    def __init__(
        self,
        pixels_per_meter: Optional[float] = None,
        homography_matrix: Optional[np.ndarray] = None,
    ) -> None:
        self.pixels_per_meter = pixels_per_meter
        self.homography_matrix = homography_matrix

    def pixel_to_world(self, x: float, y: float) -> tuple[float, float] | None:
        """Project a pixel coordinate (x, y) to world coordinates (X, Y) in metres."""
        if self.homography_matrix is not None:
            # Homogeneous perspective transform: [X', Y', W']^T = H * [x, y, 1]^T
            pt = np.array([x, y, 1.0], dtype=np.float64)
            projected = self.homography_matrix @ pt
            if projected[2] == 0:
                return None
            return float(projected[0] / projected[2]), float(projected[1] / projected[2])

        if self.pixels_per_meter and self.pixels_per_meter > 0:
            return float(x / self.pixels_per_meter), float(y / self.pixels_per_meter)

        return None
