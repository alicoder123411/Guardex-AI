from dataclasses import dataclass
import cv2
import numpy as np


@dataclass
class ColourFeatures:
    """Handcrafted colour descriptors extracted from a masked object region."""

    hsv_hist: np.ndarray  # Normalized 2D H-S histogram
    hsv_mean: np.ndarray  # [H, S, V] mean
    lab_mean: np.ndarray  # [L, a, b] mean
    lab_std: np.ndarray   # [L, a, b] std


def extract_colour_features(hsv: np.ndarray, lab: np.ndarray, mask: np.ndarray) -> ColourFeatures:
    """Compute normalized HSV histogram and LAB colour statistics inside mask."""
    hist = cv2.calcHist([hsv], [0, 1], mask, [18, 8], [0, 180, 0, 256]).flatten().astype(np.float32)
    hist_sum = float(hist.sum())
    if hist_sum > 0:
        hist /= hist_sum

    hsv_pixels = hsv[mask > 0]
    lab_pixels = lab[mask > 0]
    if hsv_pixels.size == 0 or lab_pixels.size == 0:
        return ColourFeatures(
            hsv_hist=hist,
            hsv_mean=np.zeros(3, dtype=np.float32),
            lab_mean=np.zeros(3, dtype=np.float32),
            lab_std=np.zeros(3, dtype=np.float32),
        )

    hsv_mean = np.mean(hsv_pixels, axis=0).astype(np.float32)
    # Use circular mean for Hue (0..180) so red values near 0 and 179 do not average to ~90
    angles = hsv_pixels[:, 0].astype(np.float32) * (2.0 * np.pi / 180.0)
    mean_angle = float(np.arctan2(np.mean(np.sin(angles)), np.mean(np.cos(angles))))
    if mean_angle < 0:
        mean_angle += 2.0 * np.pi
    hsv_mean[0] = mean_angle * (180.0 / (2.0 * np.pi))

    return ColourFeatures(
        hsv_hist=hist,
        hsv_mean=hsv_mean,
        lab_mean=np.mean(lab_pixels, axis=0).astype(np.float32),
        lab_std=np.std(lab_pixels, axis=0).astype(np.float32),
    )
