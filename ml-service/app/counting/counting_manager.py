import math
from typing import Literal
from app.counting.counting_line import CountingLine
from app.counting.object_counter import ObjectCounter


class CountingManager:
    """Coordinates object counting via unique track IDs or virtual line crossing,
    with minimum-hit filtering and spatial-temporal ID-switch deduplication.
    """

    def __init__(
        self,
        line: CountingLine,
        mode: Literal["unique_id", "line_crossing"] = "unique_id",
        min_hits: int = 6,
        reid_max_distance_px: float = 80.0,
        reid_max_gap_frames: int = 15,
    ) -> None:
        self.counter = ObjectCounter(line)
        self.mode = mode
        self.min_hits = min_hits
        self.reid_max_distance_px = reid_max_distance_px
        self.reid_max_gap_frames = reid_max_gap_frames
        self._hit_counts: dict[int, int] = {}
        self._first_obs: dict[int, tuple[float, float, int]] = {}
        self._last_obs: dict[int, tuple[float, float, int]] = {}
        self._merged_into: dict[int, int] = {}
        self._frame_tick: int = 0

    @property
    def total_counted(self) -> int:
        """Total unique physical objects counted."""
        return len(self.counter.counted_track_ids)

    def _find_reid_parent(self, track_id: int) -> int | None:
        """Check if a newly appearing track_id matches a recently vanished counted track."""
        fx, fy, f_tick = self._first_obs[track_id]
        for prev_id in list(self.counter.counted_track_ids):
            if prev_id == track_id or prev_id not in self._last_obs:
                continue
            lx, ly, l_tick = self._last_obs[prev_id]
            gap = f_tick - l_tick
            if 0 <= gap <= self.reid_max_gap_frames:
                if math.hypot(fx - lx, fy - ly) <= self.reid_max_distance_px:
                    return prev_id
        return None

    def process_position(self, track_id: int, centroid: tuple[float, float]) -> str | None:
        """Evaluate a track's position under the configured counting mode."""
        self._frame_tick += 1
        cx, cy = centroid

        if track_id not in self._first_obs:
            self._first_obs[track_id] = (cx, cy, self._frame_tick)
        self._last_obs[track_id] = (cx, cy, self._frame_tick)

        if self.mode == "unique_id":
            if track_id in self._merged_into:
                return None
            self._hit_counts[track_id] = self._hit_counts.get(track_id, 0) + 1
            if (
                track_id not in self.counter.counted_track_ids
                and self._hit_counts[track_id] >= self.min_hits
            ):
                parent_id = self._find_reid_parent(track_id)
                if parent_id is not None:
                    self._merged_into[track_id] = parent_id
                    return None
                self.counter.counted_track_ids.add(track_id)
                self.counter.forward_count += 1
                return "unique"
            return None

        return self.counter.check_crossing(track_id, centroid)
