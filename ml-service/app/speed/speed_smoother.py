from collections import deque


class SpeedSmoother:
    """Exponential moving average / sliding-window smoother for noisy speed readings."""

    def __init__(self, window_size: int = 5) -> None:
        self.window_size = window_size
        self._buffers: dict[int | str, deque[float]] = {}

    def update(self, key: int | str, raw_speed: float) -> float:
        """Add a raw speed sample and return the smoothed moving-average speed."""
        if key not in self._buffers:
            self._buffers[key] = deque(maxlen=self.window_size)
        self._buffers[key].append(raw_speed)
        return sum(self._buffers[key]) / len(self._buffers[key])
