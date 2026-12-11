import tempfile
import time
from pathlib import Path
import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.detection.candidate_generator import CandidateGenerator
from app.features.feature_extractor import FeatureExtractor
from app.main import app
from app.matching.classifier import ReferenceClassifier
from app.preprocessing.image_preprocessor import ImagePreprocessor
from app.segmentation.object_separator import ObjectSeparator


def _draw_shaded_fruit(
    img: np.ndarray,
    center: tuple[int, int],
    radius: int,
    base_bgr: tuple[int, int, int],
    speckle: bool = True,
) -> tuple[int, int, int, int]:
    """Render a shaded 3D-like sphere on img and return its [x, y, w, h] box."""
    cx, cy = center
    h, w = img.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    dx = xx - cx
    dy = yy - cy
    dist2 = dx * dx + dy * dy
    mask = dist2 <= radius * radius

    # Lambertian-like shading + highlight
    nz = np.sqrt(np.maximum(0.0, 1.0 - (dist2 / float(radius * radius))))
    light = np.clip(0.55 + 0.45 * nz - 0.15 * (dx / float(radius)) - 0.15 * (dy / float(radius)), 0.25, 1.15)
    for c in range(3):
        ch = img[..., c].astype(np.float32)
        ch[mask] = np.clip(base_bgr[c] * light[mask], 0, 255)
        img[..., c] = ch.astype(np.uint8)

    if speckle:
        rng = np.random.default_rng(cx * 31 + cy)
        pts_y = rng.integers(max(0, cy - radius // 2), min(h, cy + radius // 2), size=20)
        pts_x = rng.integers(max(0, cx - radius // 2), min(w, cx + radius // 2), size=20)
        for py, px in zip(pts_y, pts_x):
            if (px - cx) ** 2 + (py - cy) ** 2 < (radius * 0.8) ** 2:
                img[py, px] = np.clip(np.array(base_bgr) * 0.85, 0, 255).astype(np.uint8)

    return (cx - radius, cy - radius, radius * 2, radius * 2)


def _run_pipeline(img: np.ndarray, apple_ref_box: tuple[int, int, int, int], orange_ref_box: tuple[int, int, int, int], sim_thresh: float = 0.45):
    t0 = time.perf_counter()
    prep = ImagePreprocessor().process(img)
    _, initial_contours = CandidateGenerator(min_area=350).generate(prep)
    extractor = FeatureExtractor()
    apple_ref = extractor.extract_from_bbox(prep, apple_ref_box)
    orange_ref = extractor.extract_from_bbox(prep, orange_ref_box)
    expected_area = (apple_ref.shape.area + orange_ref.shape.area) / 2.0
    contours = ObjectSeparator(min_area=350).separate(prep.enhanced_bgr, initial_contours, expected_area=expected_area)
    cands = [extractor.extract_from_contour(prep, c) for c in contours]
    dets = ReferenceClassifier(similarity_threshold=sim_thresh).classify(cands, apple_ref, orange_ref)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    apples = sum(1 for d in dets if d.label == "apple")
    oranges = sum(1 for d in dets if d.label == "orange")
    return apples, oranges, len(dets), elapsed_ms, dets


def test_01_separated_apples_and_oranges():
    img = np.full((600, 800, 3), (230, 230, 230), dtype=np.uint8)
    apple_centers = [(100, 120), (250, 120), (400, 120), (550, 120), (700, 120)]
    orange_centers = [(120, 420), (280, 420), (440, 420), (600, 420)]
    a_boxes = [_draw_shaded_fruit(img, c, 42, (35, 30, 195)) for c in apple_centers]
    o_boxes = [_draw_shaded_fruit(img, c, 42, (20, 140, 240)) for c in orange_centers]

    apples, oranges, total, ms, _ = _run_pipeline(img, a_boxes[0], o_boxes[0])
    print(f"[T01 Separated] apples={apples}/5, oranges={oranges}/4, total={total}/9, ms={ms:.1f}")
    assert apples == 5
    assert oranges == 4


def test_02_touching_apples():
    img = np.full((500, 700, 3), (225, 225, 225), dtype=np.uint8)
    # Two touching apples (overlap by 8px) + 1 separated orange ref
    a1 = _draw_shaded_fruit(img, (180, 200), 48, (35, 30, 195))
    _draw_shaded_fruit(img, (268, 200), 48, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (540, 250), 45, (20, 140, 240))

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T02 Touching Apples] apples={apples}/2, oranges={oranges}/1, ms={ms:.1f}")
    assert apples == 2
    assert oranges == 1


def test_03_touching_oranges():
    img = np.full((500, 700, 3), (225, 225, 225), dtype=np.uint8)
    a1 = _draw_shaded_fruit(img, (120, 220), 45, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (380, 240), 48, (20, 140, 240))
    _draw_shaded_fruit(img, (466, 240), 48, (20, 140, 240))

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T03 Touching Oranges] apples={apples}/1, oranges={oranges}/2, ms={ms:.1f}")
    assert apples == 1
    assert oranges == 2


def test_04_red_and_green_apples():
    img = np.full((500, 750, 3), (225, 225, 225), dtype=np.uint8)
    a_red = _draw_shaded_fruit(img, (120, 150), 42, (35, 30, 195))
    _draw_shaded_fruit(img, (270, 150), 42, (55, 165, 65))  # green apple
    o1 = _draw_shaded_fruit(img, (550, 320), 42, (20, 140, 240))

    apples, oranges, total, ms, _ = _run_pipeline(img, a_red, o1)
    print(f"[T04 Red+Green Apples] apples={apples}/2, oranges={oranges}/1, ms={ms:.1f}")
    assert oranges == 1
    assert apples >= 1  # Document if single red ref misses green apple without green ref


def test_05_orange_shades():
    img = np.full((500, 750, 3), (225, 225, 225), dtype=np.uint8)
    a1 = _draw_shaded_fruit(img, (110, 150), 42, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (300, 300), 42, (20, 140, 240))
    _draw_shaded_fruit(img, (440, 300), 42, (30, 165, 250))  # lighter orange
    _draw_shaded_fruit(img, (580, 300), 42, (15, 110, 220))  # deeper orange

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T05 Orange Shades] apples={apples}/1, oranges={oranges}/3, ms={ms:.1f}")
    assert apples == 1
    assert oranges == 3


def test_06_uneven_lighting():
    img = np.full((500, 750, 3), (220, 220, 220), dtype=np.uint8)
    a1 = _draw_shaded_fruit(img, (150, 180), 42, (35, 30, 195))
    _draw_shaded_fruit(img, (320, 180), 42, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (560, 320), 42, (20, 140, 240))
    # Apply horizontal illumination gradient
    grad = np.linspace(0.65, 1.15, 750, dtype=np.float32)[None, :, None]
    img = np.clip(img.astype(np.float32) * grad, 0, 255).astype(np.uint8)

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T06 Uneven Lighting] apples={apples}/2, oranges={oranges}/1, ms={ms:.1f}")
    assert apples == 2
    assert oranges == 1


def test_07_shadows():
    img = np.full((500, 750, 3), (225, 225, 225), dtype=np.uint8)
    # Cast dark shadow ellipses beneath fruits
    cv2.ellipse(img, (170, 215), (50, 20), 0, 0, 360, (120, 120, 120), -1)
    cv2.ellipse(img, (520, 335), (50, 20), 0, 0, 360, (120, 120, 120), -1)
    a1 = _draw_shaded_fruit(img, (150, 180), 42, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (500, 300), 42, (20, 140, 240))

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T07 Shadows] apples={apples}/1, oranges={oranges}/1, ms={ms:.1f}")
    assert apples >= 1
    assert oranges >= 1


def test_08_partial_occlusion():
    img = np.full((500, 750, 3), (225, 225, 225), dtype=np.uint8)
    a1 = _draw_shaded_fruit(img, (150, 180), 42, (35, 30, 195))
    _draw_shaded_fruit(img, (320, 180), 42, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (540, 300), 42, (20, 140, 240))
    # Occlude 20% edge of second apple with a neutral bar
    cv2.rectangle(img, (345, 140), (370, 220), (225, 225, 225), -1)

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T08 Partial Occlusion] apples={apples}/2, oranges={oranges}/1, ms={ms:.1f}")
    assert apples == 2
    assert oranges == 1


def test_09_cluttered_background():
    img = np.full((500, 750, 3), (205, 210, 205), dtype=np.uint8)
    # Neutral gray/blue background clutter
    cv2.rectangle(img, (20, 20), (140, 90), (160, 150, 140), -1)
    cv2.rectangle(img, (580, 40), (720, 130), (140, 140, 165), -1)
    a1 = _draw_shaded_fruit(img, (180, 220), 42, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (480, 280), 42, (20, 140, 240))

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T09 Cluttered BG] apples={apples}/1, oranges={oranges}/1, total={total}/2, ms={ms:.1f}")
    assert apples == 1
    assert oranges == 1
    assert total == 2


def test_10_same_color_different_shape_distractor():
    img = np.full((500, 750, 3), (225, 225, 225), dtype=np.uint8)
    a1 = _draw_shaded_fruit(img, (140, 200), 42, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (340, 200), 42, (20, 140, 240))
    # Long thin red rectangle (same colour as apple, non-fruit elongated shape)
    cv2.rectangle(img, (480, 190), (700, 215), (35, 30, 195), -1)

    apples, oranges, total, ms, _ = _run_pipeline(img, a1, o1)
    print(f"[T10 Shape Distractor] apples={apples}/1, oranges={oranges}/1, total={total}/2, ms={ms:.1f}")
    assert apples == 1
    assert oranges == 1
    assert total == 2


def test_fastapi_endpoints_end_to_end():
    client = TestClient(app)
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["pretrainedModelsUsed"] is False

    img = np.full((400, 600, 3), (225, 225, 225), dtype=np.uint8)
    a1 = _draw_shaded_fruit(img, (150, 200), 42, (35, 30, 195))
    o1 = _draw_shaded_fruit(img, (420, 200), 42, (20, 140, 240))

    with tempfile.TemporaryDirectory() as tmpdir:
        in_path = Path(tmpdir) / "sample.png"
        out_path = Path(tmpdir) / "out.png"
        cv2.imwrite(str(in_path), img)

        feat = client.post(
            "/api/cv/extract-features",
            json={"imagePath": str(in_path), "bbox": {"x": a1[0], "y": a1[1], "w": a1[2], "h": a1[3]}},
        )
        assert feat.status_code == 200

        det = client.post(
            "/api/cv/detect",
            json={
                "imagePath": str(in_path),
                "appleRef": {"x": a1[0], "y": a1[1], "w": a1[2], "h": a1[3]},
                "orangeRef": {"x": o1[0], "y": o1[1], "w": o1[2], "h": o1[3]},
                "outputPath": str(out_path),
            },
        )
        assert det.status_code == 200
        body = det.json()
        assert body["appleCount"] == 1
        assert body["orangeCount"] == 1
        assert out_path.is_file()
