import math
import cv2
import numpy as np
from app.features.colour_features import ColourFeatures
from app.features.shape_features import ShapeFeatures
from app.features.texture_features import TextureFeatures


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    sim = float(np.dot(a, b) / (na * nb))
    return min(1.0, max(0.0, sim))


def colour_similarity(c1: ColourFeatures, c2: ColourFeatures) -> float:
    """Combine HSV histogram intersection/correlation and LAB (a, b) chroma distance."""
    # Bhattacharyya distance in [0, 1] where 0 = identical
    bhatt = float(cv2.compareHist(c1.hsv_hist, c2.hsv_hist, cv2.HISTCMP_BHATTACHARYYA))
    hist_sim = max(0.0, 1.0 - bhatt)

    # LAB chroma distance on (a, b) channels (reduces luminance/shadow sensitivity)
    ab_dist = float(np.linalg.norm(c1.lab_mean[1:] - c2.lab_mean[1:]))
    lab_sim = math.exp(-ab_dist / 35.0)

    return 0.55 * hist_sim + 0.45 * lab_sim


def shape_similarity(s1: ShapeFeatures, s2: ShapeFeatures) -> float:
    """Compare circularity, solidity, aspect ratio, and Hu moments."""
    circ_sim = max(0.0, 1.0 - abs(s1.circularity - s2.circularity))
    solid_sim = max(0.0, 1.0 - abs(s1.solidity - s2.solidity))
    ar_sim = max(0.0, 1.0 - abs(s1.aspect_ratio - s2.aspect_ratio))
    hu_dist = float(np.linalg.norm(s1.hu_moments[:4] - s2.hu_moments[:4]))
    hu_sim = math.exp(-hu_dist / 4.0)
    return 0.35 * circ_sim + 0.25 * solid_sim + 0.25 * ar_sim + 0.15 * hu_sim


def texture_similarity(t1: TextureFeatures, t2: TextureFeatures) -> float:
    """Compare uniform LBP histogram and HOG gradient vector."""
    lbp_sim = _cosine_similarity(t1.lbp_hist, t2.lbp_hist)
    hog_sim = _cosine_similarity(t1.hog_vec, t2.hog_vec)
    return 0.60 * lbp_sim + 0.40 * hog_sim
