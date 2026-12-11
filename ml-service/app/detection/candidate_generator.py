import cv2
import numpy as np
from app.preprocessing.image_preprocessor import PreprocessedImage


class CandidateGenerator:
    """Generates candidate object regions using multi-cue classical segmentation.

    Combines adaptive LAB background-distance thresholding, HSV saturation/hue cues,
    Canny edge closing, morphological cleanup, and connected-component / contour extraction.
    """

    def __init__(self, min_area: int = 400, max_area_ratio: float = 0.85) -> None:
        self.min_area = min_area
        self.max_area_ratio = max_area_ratio

    def _estimate_border_lab(self, lab: np.ndarray) -> np.ndarray:
        """Estimate background LAB color from a 10px border strip around the image."""
        h, w = lab.shape[:2]
        pad = max(2, min(12, h // 20, w // 20))
        border_pixels = np.concatenate(
            [
                lab[:pad, :, :].reshape(-1, 3),
                lab[-pad:, :, :].reshape(-1, 3),
                lab[:, :pad, :].reshape(-1, 3),
                lab[:, -pad:, :].reshape(-1, 3),
            ],
            axis=0,
        )
        return np.median(border_pixels, axis=0).astype(np.float32)

    def generate(self, prep: PreprocessedImage) -> tuple[np.ndarray, list[np.ndarray]]:
        """Return a binary foreground mask and filtered candidate contours."""
        h, w = prep.gray.shape[:2]
        min_area = max(self.min_area, int(h * w * 0.004))
        max_area = int(h * w * self.max_area_ratio)

        # 1. Adaptive LAB chroma/luminance distance from background + Otsu threshold
        bg_lab = self._estimate_border_lab(prep.lab)
        lab_f = prep.lab.astype(np.float32)
        # Weight a/b chroma channels slightly higher than L to reduce shadow sensitivity
        diff_l = (lab_f[..., 0] - bg_lab[0]) * 0.6
        diff_a = (lab_f[..., 1] - bg_lab[1]) * 1.2
        diff_b = (lab_f[..., 2] - bg_lab[2]) * 1.2
        dist = np.sqrt(diff_l ** 2 + diff_a ** 2 + diff_b ** 2)
        dist_u8 = np.clip(dist * (255.0 / max(1.0, float(np.percentile(dist, 99)))), 0, 255).astype(np.uint8)
        _, lab_mask = cv2.threshold(dist_u8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # 2. Multi-cue HSV colorfulness + separate fruit hue bands so touching red/orange fruits stay separated
        s_ch = prep.hsv[..., 1]
        v_ch = prep.hsv[..., 2]
        sat_mask = cv2.inRange(s_ch, 45, 255) & cv2.inRange(v_ch, 35, 255)

        red_band = cv2.inRange(prep.hsv, np.array([0, 60, 35]), np.array([8, 255, 255])) | cv2.inRange(
            prep.hsv, np.array([162, 60, 35]), np.array([179, 255, 255])
        )
        orange_band = cv2.inRange(prep.hsv, np.array([9, 140, 70]), np.array([25, 255, 255]))
        green_band = cv2.inRange(prep.hsv, np.array([30, 55, 45]), np.array([82, 255, 255]))

        kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

        valid_contours: list[np.ndarray] = []
        clean_mask = np.zeros_like(prep.gray)
        band_hit = False

        # Check if the image border itself is saturated (wall-to-wall fruit with no background)
        pad = max(2, min(12, h // 20, w // 20))
        border_s = np.concatenate(
            [s_ch[:pad, :].ravel(), s_ch[-pad:, :].ravel(), s_ch[:, :pad].ravel(), s_ch[:, -pad:].ravel()]
        )
        has_neutral_bg = float(np.median(border_s)) <= 100.0

        for band in (red_band, orange_band, green_band):
            band_fg = (band & lab_mask) if has_neutral_bg else (band & sat_mask)
            if np.count_nonzero(band_fg) < min_area:
                band_fg = band & sat_mask
            if np.count_nonzero(band_fg) < min_area:
                continue
            band_hit = True
            fg_m = cv2.morphologyEx(band_fg, cv2.MORPH_CLOSE, kernel_close)
            fg_m = cv2.morphologyEx(fg_m, cv2.MORPH_OPEN, kernel_open)
            cnts, _ = cv2.findContours(fg_m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in cnts:
                area = cv2.contourArea(cnt)
                if min_area <= area <= max_area:
                    valid_contours.append(cnt)
                    cv2.drawContours(clean_mask, [cnt], -1, 255, thickness=cv2.FILLED)

        if not band_hit:
            fg_m = cv2.morphologyEx(lab_mask & sat_mask, cv2.MORPH_CLOSE, kernel_close)
            fg_m = cv2.morphologyEx(fg_m, cv2.MORPH_OPEN, kernel_open)
            cnts, _ = cv2.findContours(fg_m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in cnts:
                area = cv2.contourArea(cnt)
                if min_area <= area <= max_area:
                    valid_contours.append(cnt)
                    cv2.drawContours(clean_mask, [cnt], -1, 255, thickness=cv2.FILLED)

        return clean_mask, valid_contours
