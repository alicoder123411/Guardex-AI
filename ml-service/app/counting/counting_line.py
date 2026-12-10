from dataclasses import dataclass


@dataclass
class CountingLine:
    """Virtual counting line defined by two image-space endpoints."""

    start: tuple[float, float]
    end: tuple[float, float]

    def signed_side(self, point: tuple[float, float]) -> float:
        """Compute 2D cross-product sign to determine which side of the line a point lies on.

        Math: (x2 - x1)*(py - y1) - (y2 - y1)*(px - x1)
        Positive/negative values indicate opposite sides; 0 lies on the line.
        """
        x1, y1 = self.start
        x2, y2 = self.end
        px, py = point
        return (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
