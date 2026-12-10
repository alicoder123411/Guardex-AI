from app.speed.belt_speed import BeltSpeedEstimator
from app.speed.object_speed import ObjectSpeedEstimator
from app.speed.pixel_calibration import PixelCalibration
from app.tracking.track_history import TrackHistory


def test_object_speed_estimator_calibrated():
    calibration = PixelCalibration(pixels_per_meter=100.0)
    estimator = ObjectSpeedEstimator(calibration)
    history = TrackHistory()
    history.append(1, 0.0, 0.0, timestamp=0.0, frame_index=0)
    history.append(1, 200.0, 0.0, timestamp=2.0, frame_index=60)

    speed = estimator.estimate_speed(1, history)
    assert speed == 1.0


def test_belt_speed_reports_unavailable_without_texture():
    calibration = PixelCalibration(pixels_per_meter=100.0)
    estimator = BeltSpeedEstimator(calibration)
    result = estimator.estimate_from_flow(None, None, dt_seconds=0.033, has_sufficient_texture=False)
    assert result.status == "unavailable"
    assert result.speed_mps is None
