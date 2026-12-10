from typing import Literal, Optional
import cv2
import numpy as np


class OpticalFlowEstimator:
    """Computes belt surface motion using the pretrained torchvision RAFT Small model."""

    def __init__(
        self,
        method: Literal["raft"] = "raft",
        min_texture_std: float = 6.0,
    ) -> None:
        self.method = method
        self.min_texture_std = min_texture_std
        self._raft_model = None

    def _get_raft_model(self):
        if self._raft_model is None:
            from torchvision.models.optical_flow import Raft_Small_Weights, raft_small

            self._raft_model = raft_small(weights=Raft_Small_Weights.DEFAULT).eval()
        return self._raft_model

    def _has_sufficient_texture(self, gray: np.ndarray, mask: Optional[np.ndarray]) -> bool:
        """Check pixel intensity standard deviation inside the belt ROI.

        Flat/featureless surfaces yield unreliable optical flow; report insufficient
        texture rather than fabricating a belt speed.
        """
        roi_pixels = gray[mask > 0] if mask is not None else gray.ravel()
        if roi_pixels.size == 0:
            return False
        return float(np.std(roi_pixels)) >= self.min_texture_std

    def _select_valid_mask(self, c_gray: np.ndarray, r_mask: Optional[np.ndarray]) -> np.ndarray:
        if r_mask is not None:
            return r_mask > 0
        gx = cv2.Sobel(c_gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(c_gray, cv2.CV_32F, 0, 1, ksize=3)
        return cv2.magnitude(gx, gy) > 12.0

    def compute_displacement(
        self,
        prev_gray: np.ndarray,
        curr_gray: np.ndarray,
        mask: Optional[np.ndarray] = None,
    ) -> tuple[Optional[float], Optional[float], bool]:
        """Estimate median (dx, dy) pixel displacement via pretrained RAFT Small."""
        if prev_gray is None or curr_gray is None or prev_gray.shape != curr_gray.shape:
            return None, None, False

        if not self._has_sufficient_texture(curr_gray, mask):
            return None, None, False

        import torch

        height, width = curr_gray.shape[:2]
        scale = min(1.0, 320.0 / float(width)) if width > 320 else 1.0
        new_w = max(8, (int(width * scale) // 8) * 8)
        new_h = max(8, (int(height * scale) // 8) * 8)
        scale_x = new_w / float(width)
        scale_y = new_h / float(height)

        p_gray = cv2.resize(prev_gray, (new_w, new_h), interpolation=cv2.INTER_AREA)
        c_gray = cv2.resize(curr_gray, (new_w, new_h), interpolation=cv2.INTER_AREA)
        r_mask = cv2.resize(mask, (new_w, new_h), interpolation=cv2.INTER_NEAREST) if mask is not None else None

        model = self._get_raft_model()
        p_rgb = cv2.cvtColor(p_gray, cv2.COLOR_GRAY2RGB)
        c_rgb = cv2.cvtColor(c_gray, cv2.COLOR_GRAY2RGB)
        # RAFT expects float32 tensors scaled to [-1, 1] with shape (1, 3, H, W)
        t1 = torch.from_numpy(p_rgb).permute(2, 0, 1).unsqueeze(0).float() / 127.5 - 1.0
        t2 = torch.from_numpy(c_rgb).permute(2, 0, 1).unsqueeze(0).float() / 127.5 - 1.0
        with torch.no_grad():
            flow_tensor = model(t1, t2)[-1][0]
        flow = flow_tensor.permute(1, 2, 0).cpu().numpy()

        valid_mask = self._select_valid_mask(c_gray, r_mask)
        if not np.any(valid_mask):
            return None, None, False

        dx_vals = flow[..., 0][valid_mask]
        dy_vals = flow[..., 1][valid_mask]
        return float(np.median(dx_vals) / scale_x), float(np.median(dy_vals) / scale_y), True
