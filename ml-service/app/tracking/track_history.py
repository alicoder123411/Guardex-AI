from collections import deque
from dataclasses import dataclass


@dataclass
class TrackPoint:
    """Single timestamped centroid position for a tracked object."""

    x: float
    y: float
    timestamp: float
    frame_index: int


class TrackHistory:
    """Stores bounded position history per tracking ID for crossing and speed math."""

    def __init__(self, max_points: int = 120) -> None:
        self.max_points = max_points
        self._history: dict[int, deque[TrackPoint]] = {}

    def append(self, track_id: int, x: float, y: float, timestamp: float, frame_index: int) -> None:
        """Append a centroid observation for the given track ID."""
        if track_id not in self._history:
            self._history[track_id] = deque(maxlen=self.max_points)
        self._history[track_id].append(TrackPoint(x=x, y=y, timestamp=timestamp, frame_index=frame_index))

    def get(self, track_id: int) -> list[TrackPoint]:
        """Return recorded track points for the given track ID."""
        return list(self._history.get(track_id, ()))
