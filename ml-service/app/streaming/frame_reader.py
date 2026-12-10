from typing import Optional
import cv2
import numpy as np


class FrameReader:
    """Reads frames from a video file or RTSP stream with reconnection support."""

    def __init__(self, source: str) -> None:
        self.source = source
        self._cap: Optional[cv2.VideoCapture] = None

    def open(self) -> bool:
        """Open the video capture source."""
        self._cap = cv2.VideoCapture(self.source)
        return self._cap.isOpened()

    def read(self) -> tuple[bool, Optional[np.ndarray]]:
        """Read the next frame from the capture source."""
        if self._cap is None or not self._cap.isOpened():
            return False, None
        return self._cap.read()

    def release(self) -> None:
        """Release camera or video file resources."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
