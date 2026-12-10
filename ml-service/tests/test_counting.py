from app.counting.counting_line import CountingLine
from app.counting.counting_manager import CountingManager
from app.counting.object_counter import ObjectCounter


def test_object_counter_counts_single_crossing():
    line = CountingLine(start=(100.0, 0.0), end=(100.0, 200.0))
    counter = ObjectCounter(line)

    assert counter.check_crossing(1, (80.0, 100.0)) is None
    assert counter.check_crossing(1, (120.0, 100.0)) in {"forward", "backward"}
    # Same track ID cannot be counted twice
    assert counter.check_crossing(1, (80.0, 100.0)) is None
    assert len(counter.counted_track_ids) == 1


def test_counting_manager_unique_id_mode():
    line = CountingLine(start=(0.0, 0.0), end=(0.0, 100.0))
    manager = CountingManager(line, mode="unique_id", min_hits=2)

    assert manager.process_position(10, (10.0, 10.0)) is None
    assert manager.process_position(10, (12.0, 10.0)) == "unique"
    assert manager.process_position(10, (14.0, 10.0)) is None
    assert manager.total_counted == 1


def test_counting_manager_merges_id_switch():
    line = CountingLine(start=(0.0, 0.0), end=(0.0, 100.0))
    manager = CountingManager(line, mode="unique_id", min_hits=2, reid_max_distance_px=50.0, reid_max_gap_frames=10)

    manager.process_position(1, (100.0, 100.0))
    assert manager.process_position(1, (105.0, 100.0)) == "unique"
    # ID 2 appears right next to where ID 1 vanished -> merged, not double-counted
    manager.process_position(2, (110.0, 100.0))
    assert manager.process_position(2, (115.0, 100.0)) is None
    assert manager.total_counted == 1
