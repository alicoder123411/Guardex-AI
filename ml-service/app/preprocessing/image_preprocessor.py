from dataclasses import dataclass
import cv2
import numpy as np


@dataclass
class PreprocessedImage:
    """Container for preprocessed image representations used by classical CV stages."""

    original_bgr: np.ndarray
    resized_bgr: np.ndarray
    enhanced_bgr: np.ndarray
    gray: np.ndarray
    hsv: np.ndarray
    lab: np.ndarray
    scale: float


class ImagePreprocessor:
    """Validates, resizes, denoises, enhances contrast, and converts color spaces."""

    def __init__(self, max_dim: int = 1280) -> None:
        self.max_dim = max_dim

    def process(self, image_bgr: np.ndarray) -> PreprocessedImage:
        """Run validation, aspect-preserving resize, Gaussian/bilateral denoising, and CLAHE."""
        if image_bgr is None or not isinstance(image_bgr, np.ndarray) or image_bgr.size == 0:
            raise ValueError("Input image is empty or invalid.")
        if image_bgr.ndim != 3 or image_bgr.shape[2] != 3:
            raise ValueError("Input image must be a 3-channel BGR image.")

        h, w = image_bgr.shape[:2]
        scale = min(1.0, float(self.max_dim) / float(max(h, w)))
        if scale < 1.0:
            new_w = max(1, int(round(w * scale)))
            new_h = max(1, int(round(h * scale)))
            resized = cv2.resize(image_bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)
        else:
            resized = image_bgr.copy()

        # Gaussian blur + edge-preserving bilateral filter for noise reduction
        blurred = cv2.GaussianBlur(resized, (5, 5), 0)
        denoised = cv2.bilateralFilter(blurred, d=5, sigmaColor=35, sigmaSpace=35)

        # Contrast enhancement via CLAHE on LAB L-channel (preserves hue/chroma)
        lab_raw = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
        l_ch, a_ch, b_ch = cv2.split(lab_raw)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_eq = clahe.apply(l_ch)
        lab_eq = cv2.merge((l_eq, a_ch, b_ch))
        enhanced_bgr = cv2.cvtColor(lab_eq, cv2.COLOR_LAB2BGR)

        gray = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2LAB)

        return PreprocessedImage(
            original_bgr=image_bgr,
            resized_bgr=resized,
            enhanced_bgr=enhanced_bgr,
            gray=gray,
            hsv=hsv,
            lab=lab,
            scale=scale,
        )
