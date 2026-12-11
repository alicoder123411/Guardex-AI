import cv2
import numpy as np
from scipy import ndimage as ndi
from skimage.feature import peak_local_max
from skimage.segmentation import watershed as skimage_watershed


def separate_with_watershed(
    image_bgr: np.ndarray,
    region_mask: np.ndarray,
    min_distance_px: int = 18,
    min_area: int = 300,
) -> list[np.ndarray]:
    """Separate touching objects inside region_mask using Distance Transform + Watershed."""
    dist = cv2.distanceTransform(region_mask, cv2.DIST_L2, 5)
    if float(dist.max()) <= 0:
        return []

    # Find local maxima on the distance map as object centers
    coords = peak_local_max(
        dist,
        min_distance=max(8, min_distance_px),
        threshold_rel=0.22,
        labels=region_mask,
    )

    if len(coords) <= 1:
        contours, _ = cv2.findContours(region_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        return [c for c in contours if cv2.contourArea(c) >= min_area]

    markers = np.zeros(region_mask.shape, dtype=np.int32)
    for idx, (r, c) in enumerate(coords, start=1):
        markers[r, c] = idx

    # Dilate seed markers slightly before watershed
    markers = ndi.grey_dilation(markers, size=(3, 3))
    labels = skimage_watershed(-dist, markers, mask=region_mask > 0)

    separated_contours: list[np.ndarray] = []
    for label_id in range(1, int(labels.max()) + 1):
        comp_mask = np.where(labels == label_id, 255, 0).astype(np.uint8)
        cnts, _ = cv2.findContours(comp_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in cnts:
            if cv2.contourArea(cnt) >= min_area:
                separated_contours.append(cnt)

    return separated_contours
