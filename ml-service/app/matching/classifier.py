import math
from dataclasses import dataclass
import numpy as np
from app.features.feature_extractor import ObjectFeatures
from app.matching.feature_matcher import FeatureMatcher, MatchScore


@dataclass
class ClassifiedDetection:
    """Final classical CV detection with bounding box, class label, and similarity score."""

    label: str
    bbox: list[int]  # [x1, y1, x2, y2]
    similarity: float
    colour_score: float
    shape_score: float
    texture_score: float


def _is_duplicate_box(box_a: list[int], box_b: list[int], iou_thresh: float) -> bool:
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw = max(0, ix2 - ix1)
    ih = max(0, iy2 - iy1)
    inter = iw * ih
    if inter == 0:
        return False
    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    union = area_a + area_b - inter
    iou = float(inter) / float(union) if union > 0 else 0.0
    min_area = min(area_a, area_b)
    containment = float(inter) / float(min_area) if min_area > 0 else 0.0
    return iou > iou_thresh or containment > 0.65


class ReferenceClassifier:
    """Classifies candidates by comparing handcrafted features against apple & orange references."""

    def __init__(
        self,
        matcher: FeatureMatcher | None = None,
        similarity_threshold: float = 0.45,
        min_circularity: float = 0.18,
        min_solidity: float = 0.72,
        nms_iou_threshold: float = 0.45,
    ) -> None:
        self.matcher = matcher or FeatureMatcher()
        self.similarity_threshold = similarity_threshold
        self.min_circularity = min_circularity
        self.min_solidity = min_solidity
        self.nms_iou_threshold = nms_iou_threshold

    def _is_valid_fruit_shape(self, candidate: ObjectFeatures) -> bool:
        """Reject non-fruit shapes (e.g., elongated bars/pencils or jagged background clutter)."""
        return (
            candidate.shape.circularity >= self.min_circularity
            and candidate.shape.solidity >= self.min_solidity
            and candidate.shape.aspect_ratio >= 0.45
        )

    def classify(
        self,
        candidates: list[ObjectFeatures],
        apple_ref: ObjectFeatures,
        orange_ref: ObjectFeatures,
    ) -> list[ClassifiedDetection]:
        """Classify candidates as 'apple' or 'orange', reject invalid/low-similarity regions, and deduplicate."""
        raw_detections: list[ClassifiedDetection] = []

        for cand in candidates:
            if not self._is_valid_fruit_shape(cand):
                continue

            apple_score: MatchScore = self.matcher.match(cand, apple_ref)
            orange_score: MatchScore = self.matcher.match(cand, orange_ref)

            if apple_score.total >= orange_score.total:
                best_label = "apple"
                best = apple_score
            else:
                best_label = "orange"
                best = orange_score

            # Require both overall similarity and non-trivial colour match
            if best.total < self.similarity_threshold or best.colour < 0.35:
                continue

            x, y, w, h = cand.bbox
            raw_detections.append(
                ClassifiedDetection(
                    label=best_label,
                    bbox=[x, y, x + w, y + h],
                    similarity=best.total,
                    colour_score=best.colour,
                    shape_score=best.shape,
                    texture_score=best.texture,
                )
            )

        # Duplicate / overlapping bounding-box removal (NMS by handcrafted similarity score)
        raw_detections.sort(key=lambda d: d.similarity, reverse=True)
        kept: list[ClassifiedDetection] = []
        for det in raw_detections:
            if any(_is_duplicate_box(det.bbox, k.bbox, self.nms_iou_threshold) for k in kept):
                continue
            kept.append(det)

        return kept

    def _auto_colour_scores(self, cand: ObjectFeatures) -> tuple[float, float]:
        """Compute classical LAB + HSV prototype scores for (apple, orange) without reference boxes."""
        h_mean = float(cand.colour.hsv_mean[0])
        s_mean = float(cand.colour.hsv_mean[1])
        v_mean = float(cand.colour.hsv_mean[2])
        a_lab = float(cand.colour.lab_mean[1])
        b_lab = float(cand.colour.lab_mean[2])

        # Reject low-saturation / dark shadow background regions (e.g. grey wall, curtain shadow)
        if s_mean < 70.0 or v_mean < 95.0:
            return 0.0, 0.0

        # Circular hue distance on [0, 180)
        def hue_dist(h1: float, h2: float) -> float:
            d = abs(h1 - h2)
            return min(d, 180.0 - d)

        # Red apple prototype: hue ~0/178, high LAB a* (~165), a* dominant over b*
        red_apple_score = 0.0
        if a_lab >= 145.0 and (b_lab - a_lab) <= 10.0:
            red_h_sim = math.exp(-hue_dist(h_mean, 2.0) / 10.0)
            red_lab_dist = math.hypot((a_lab - 165.0) * 1.1, (b_lab - 145.0) * 0.7)
            red_apple_score = 0.55 * red_h_sim + 0.45 * math.exp(-red_lab_dist / 35.0)

        # Green apple prototype: hue ~48, low LAB a* (~102), moderate-high LAB b* (~150)
        green_apple_score = 0.0
        if a_lab <= 116.0:
            green_h_sim = math.exp(-hue_dist(h_mean, 48.0) / 14.0)
            green_lab_dist = math.hypot((a_lab - 102.0) * 1.1, (b_lab - 150.0) * 0.7)
            green_apple_score = 0.55 * green_h_sim + 0.45 * math.exp(-green_lab_dist / 35.0)

        apple_colour = max(red_apple_score, green_apple_score)

        # Orange prototype: vivid orange requires high saturation & LAB b* >= 156
        orange_colour = 0.0
        if b_lab >= 156.0 and s_mean >= 115.0:
            orange_h_sim = math.exp(-hue_dist(h_mean, 15.0) / 7.5)
            orange_lab_dist = math.hypot((a_lab - 152.0) * 0.9, (b_lab - 178.0) * 1.1)
            orange_colour = 0.55 * orange_h_sim + 0.45 * math.exp(-orange_lab_dist / 32.0)

        return float(apple_colour), float(orange_colour)

    def classify_auto(self, candidates: list[ObjectFeatures]) -> list[ClassifiedDetection]:
        """Classify candidates automatically using classical LAB/HSV/shape fruit prototypes."""
        raw_detections: list[ClassifiedDetection] = []

        for cand in candidates:
            if not self._is_valid_fruit_shape(cand):
                continue

            apple_col, orange_col = self._auto_colour_scores(cand)
            if apple_col >= orange_col:
                best_label = "apple"
                colour_score = apple_col
            else:
                best_label = "orange"
                colour_score = orange_col

            shape_score = min(
                1.0,
                0.45 * cand.shape.circularity + 0.35 * cand.shape.solidity + 0.20 * cand.shape.aspect_ratio,
            )
            texture_score = float(min(1.0, np.linalg.norm(cand.texture.lbp_hist)))
            total_score = round(0.60 * colour_score + 0.30 * shape_score + 0.10 * texture_score, 4)

            if total_score < self.similarity_threshold or colour_score < 0.38:
                continue

            x, y, w, h = cand.bbox
            raw_detections.append(
                ClassifiedDetection(
                    label=best_label,
                    bbox=[x, y, x + w, y + h],
                    similarity=total_score,
                    colour_score=round(colour_score, 4),
                    shape_score=round(shape_score, 4),
                    texture_score=round(texture_score, 4),
                )
            )

        raw_detections.sort(key=lambda d: d.similarity, reverse=True)
        kept: list[ClassifiedDetection] = []
        for det in raw_detections:
            if any(_is_duplicate_box(det.bbox, k.bbox, self.nms_iou_threshold) for k in kept):
                continue
            kept.append(det)

        return kept
