from app.detection.yolo_detector import Detection


def extract_bboxes_and_scores(detections: list[Detection]) -> tuple[list[list[float]], list[float], list[int]]:
    """Separate detections into parallel lists of bounding boxes, confidences, and class IDs."""
    boxes = [d.bbox for d in detections]
    scores = [d.confidence for d in detections]
    class_ids = [d.class_id for d in detections]
    return boxes, scores, class_ids
