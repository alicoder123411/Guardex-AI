from app.counting.counting_line import CountingLine


class ObjectCounter:
    """Counts unique objects crossing a virtual counting line without duplicate counts.

    Note: A tracking ID alone is not a permanent object identity across long occlusions
    or ID switches; CountingManager coordinates spatial/temporal deduplication hooks.
    """

    def __init__(self, line: CountingLine) -> None:
        self.line = line
        self.counted_track_ids: set[int] = set()
        self.forward_count: int = 0
        self.backward_count: int = 0
        self._last_side: dict[int, float] = {}

    def check_crossing(self, track_id: int, centroid: tuple[float, float]) -> str | None:
        """Check whether a track crossed the counting line since its last observation.

        Returns 'forward', 'backward', or None.
        """
        current_side = self.line.signed_side(centroid)
        prev_side = self._last_side.get(track_id)
        self._last_side[track_id] = current_side

        if prev_side is None or track_id in self.counted_track_ids:
            return None

        # Crossing occurs when the signed side flips sign between consecutive observations
        if prev_side < 0 <= current_side:
            self.counted_track_ids.add(track_id)
            self.forward_count += 1
            return "forward"
        if prev_side > 0 >= current_side:
            self.counted_track_ids.add(track_id)
            self.backward_count += 1
            return "backward"
        return None
