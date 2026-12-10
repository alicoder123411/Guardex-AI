from app.detection.class_filter import ClassFilter
from app.detection.yolo_detector import Detection


def test_class_filter_filters_by_class_and_confidence():
    detections = [
        Detection(bbox=[0, 0, 10, 10], confidence=0.85, class_id=0, label="box"),
        Detection(bbox=[0, 0, 10, 10], confidence=0.30, class_id=0, label="box"),
        Detection(bbox=[0, 0, 10, 10], confidence=0.90, class_id=1, label="person"),
    ]
    flt = ClassFilter(allowed_classes=["box"], min_confidence=0.5)
    result = flt.filter(detections)
    assert len(result) == 1
    assert result[0].label == "box"
