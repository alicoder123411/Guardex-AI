from app.tracking.byte_tracker import TrackedObject


class TrackManager:
    """Maintains active tracks and handles temporary missed detections."""

    def __init__(self, max_age_frames: int = 30) -> None:
        self.max_age_frames = max_age_frames
        self.active_tracks: dict[int, TrackedObject] = {}
        self.missed_counts: dict[int, int] = {}

    def update_tracks(self, tracked_objects: list[TrackedObject]) -> dict[int, TrackedObject]:
        """Update active track registry and prune stale tracks exceeding max_age_frames."""
        seen_ids = set()
        for obj in tracked_objects:
            self.active_tracks[obj.track_id] = obj
            self.missed_counts[obj.track_id] = 0
            seen_ids.add(obj.track_id)

        for track_id in list(self.active_tracks.keys()):
            if track_id not in seen_ids:
                self.missed_counts[track_id] = self.missed_counts.get(track_id, 0) + 1
                if self.missed_counts[track_id] > self.max_age_frames:
                    self.active_tracks.pop(track_id, None)
                    self.missed_counts.pop(track_id, None)

        return self.active_tracks
