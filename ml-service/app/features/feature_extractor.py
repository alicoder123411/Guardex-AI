from dataclasses import dataclass
import cv2
import numpy as np
from app.features.colour_features import ColourFeatures, extract_colour_features
from app.features.shape_features import ShapeFeatures, extract_shape_features
from app.features.texture_features import TextureFeatures, extract_texture_features
from app.preprocessing.image_preprocessor import PreprocessedImage


@dataclass
class ObjectFeatures:
    """Unified handcrafted feature bundle for a candidate or reference region."""

    bbox: tuple[int, int, int, int]  # (x, y, w, h)
    colour: ColourFeatures
    shape: ShapeFeatures
    texture: TextureFeatures


class FeatureExtractor:
    """Extracts colour, shape, and texture features for contours or reference boxes."""

    def extract_from_contour(self, prep: PreprocessedImage, contour: np.ndarray) -> ObjectFeatures:
        """Extract all handcrafted features for a single segmented contour."""
        mask = np.zeros(prep.gray.shape[:2], dtype=np.uint8)
        cv2.drawContours(mask, [contour], -1, 255, thickness=cv2.FILLED)
        x, y, w, h = cv2.boundingRect(contour)
        return ObjectFeatures(
            bbox=(int(x), int(y), int(w), int(h)),
            colour=extract_colour_features(prep.hsv, prep.lab, mask),
            shape=extract_shape_features(contour),
            texture=extract_texture_features(prep.gray, mask, (int(x), int(y), int(w), int(h))),
        )

    def extract_from_bbox(self, prep: PreprocessedImage, bbox: tuple[int, int, int, int]) -> ObjectFeatures:
        """Extract features from a user-selected reference bounding box (x, y, w, h)."""
        x, y, w, h = bbox
        ih, iw = prep.gray.shape[:2]
        x1 = max(0, min(iw - 1, int(round(x))))
        y1 = max(0, min(ih - 1, int(round(y))))
        x2 = max(x1 + 1, min(iw, int(round(x + w))))
        y2 = max(y1 + 1, min(ih, int(round(y + h))))

        # Refine the reference box with an elliptical inner mask to avoid background corners
        mask = np.zeros((ih, iw), dtype=np.uint8)
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        ax = max(1, int((x2 - x1) * 0.42))
        ay = max(1, int((y2 - y1) * 0.42))
        cv2.ellipse(mask, (cx, cy), (ax, ay), 0, 0, 360, 255, -1)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contour = contours[0] if contours else np.array([[[x1, y1]], [[x2, y1]], [[x2, y2]], [[x1, y2]]])

        return ObjectFeatures(
            bbox=(x1, y1, x2 - x1, y2 - y1),
            colour=extract_colour_features(prep.hsv, prep.lab, mask),
            shape=extract_shape_features(contour),
            texture=extract_texture_features(prep.gray, mask, (x1, y1, x2 - x1, y2 - y1)),
        )
