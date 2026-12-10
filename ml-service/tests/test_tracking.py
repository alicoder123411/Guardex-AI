from app.tracking.byte_tracker import TrackedObject
from app.tracking.track_manager import TrackManager


def test_track_manager_prunes_stale_tracks():
    manager = TrackManager(max_age_frames=1)
    obj = TrackedObject(track_id=1, bbox=[0, 0, 10, 10], confidence=0.9, class_id=0, label="box")
    manager.update_tracks([obj])
    assert 1 in manager.active_tracks

    # Frame 1 missed -> kept
    manager.update_tracks([])
    assert 1 in manager.active_tracks

    # Frame 2 missed -> pruned
    manager.update_tracks([])
    assert 1 not in manager.active_tracks
