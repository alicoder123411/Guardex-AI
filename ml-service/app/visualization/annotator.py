import cv2
import numpy as np
from app.matching.classifier import ClassifiedDetection


class DetectionAnnotator:
    """Draws bounding boxes, class labels, similarity scores, and counts onto images."""

    COLORS = {
        "apple": (60, 60, 235),    # Crimson red in BGR
        "orange": (0, 145, 255),   # Vivid orange in BGR
    }

    def annotate(
        self,
        image_bgr: np.ndarray,
        detections: list[ClassifiedDetection],
        scale: float = 1.0,
    ) -> np.ndarray:
        """Render bounding boxes, labels, similarity scores, and count banner."""
        canvas = image_bgr.copy()
        inv_scale = 1.0 / scale if scale > 0 else 1.0

        apple_count = sum(1 for d in detections if d.label == "apple")
        orange_count = sum(1 for d in detections if d.label == "orange")
        total_count = len(detections)

        for det in detections:
            x1, y1, x2, y2 = [int(round(v * inv_scale)) for v in det.bbox]
            color = self.COLORS.get(det.label, (200, 200, 50))
            cv2.rectangle(canvas, (x1, y1), (x2, y2), color, 2)

            text = f"{det.label} {det.similarity:.2f}"
            (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
            cv2.rectangle(canvas, (x1, max(0, y1 - th - 10)), (x1 + tw + 10, y1), color, -1)
            cv2.putText(
                canvas,
                text,
                (x1 + 5, max(th + 2, y1 - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )

        # Top-left summary HUD
        summary = f"Apples: {apple_count} | Oranges: {orange_count} | Total: {total_count}"
        (sw, sh), _ = cv2.getTextSize(summary, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)
        cv2.rectangle(canvas, (10, 10), (sw + 30, sh + 28), (15, 23, 42), -1)
        cv2.putText(
            canvas,
            summary,
            (20, sh + 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (248, 250, 252),
            2,
            cv2.LINE_AA,
        )
        return canvas
