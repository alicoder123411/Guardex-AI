from dataclasses import dataclass
import cv2
import numpy as np
from skimage.feature import hog, local_binary_pattern


@dataclass
class TextureFeatures:
    """Handcrafted texture descriptors combining LBP and HOG."""

    lbp_hist: np.ndarray
    hog_vec: np.ndarray


def extract_texture_features(gray: np.ndarray, mask: np.ndarray, bbox: tuple[int, int, int, int]) -> TextureFeatures:
    """Compute uniform LBP histogram and HOG descriptor on the masked ROI crop."""
    x, y, w, h = bbox
    x2 = min(gray.shape[1], x + w)
    y2 = min(gray.shape[0], y + h)
    x1 = max(0, x)
    y1 = max(0, y)

    crop_gray = gray[y1:y2, x1:x2]
    crop_mask = mask[y1:y2, x1:x2]

    if crop_gray.size == 0:
        return TextureFeatures(
            lbp_hist=np.zeros(10, dtype=np.float32),
            hog_vec=np.zeros(324, dtype=np.float32),
        )

    masked_crop = cv2.bitwise_and(crop_gray, crop_gray, mask=crop_mask)
    resized_crop = cv2.resize(masked_crop, (64, 64), interpolation=cv2.INTER_AREA)

    # Local Binary Patterns (P=8, R=1, uniform -> 10 bins)
    lbp = local_binary_pattern(resized_crop, P=8, R=1, method="uniform")
    lbp_hist, _ = np.histogram(lbp.ravel(), bins=10, range=(0, 10))
    lbp_hist = lbp_hist.astype(np.float32)
    lbp_sum = float(lbp_hist.sum())
    if lbp_sum > 0:
        lbp_hist /= lbp_sum

    # Histogram of Oriented Gradients on 64x64 patch
    hog_vec = hog(
        resized_crop,
        orientations=9,
        pixels_per_cell=(16, 16),
        cells_per_block=(2, 2),
        block_norm="L2-Hys",
        feature_vector=True,
    ).astype(np.float32)

    return TextureFeatures(lbp_hist=lbp_hist, hog_vec=hog_vec)
