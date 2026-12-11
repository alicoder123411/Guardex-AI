from pathlib import Path
import time
from typing import Optional
import cv2
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.config.settings import get_settings
from app.detection.candidate_generator import CandidateGenerator
from app.features.feature_extractor import FeatureExtractor
from app.matching.classifier import ReferenceClassifier
from app.preprocessing.image_preprocessor import ImagePreprocessor
from app.segmentation.object_separator import ObjectSeparator
from app.visualization.annotator import DetectionAnnotator

router = APIRouter(prefix="/api/cv", tags=["classical-cv"])


class BoundingBoxInput(BaseModel):
    """Reference object bounding box in original image pixel coordinates [x, y, w, h]."""

    x: float
    y: float
    w: float = Field(..., gt=0)
    h: float = Field(..., gt=0)


class ExtractFeaturesRequest(BaseModel):
    """Request payload for extracting handcrafted features from a single region."""

    imagePath: str
    bbox: BoundingBoxInput


class DetectConfigInput(BaseModel):
    """Optional classical CV tuning parameters."""

    similarityThreshold: Optional[float] = None
    minArea: Optional[int] = None


class DetectRequest(BaseModel):
    """Request payload for apple & orange detection (with optional reference boxes)."""

    imagePath: str
    appleRef: Optional[BoundingBoxInput] = None
    orangeRef: Optional[BoundingBoxInput] = None
    outputPath: str
    config: DetectConfigInput = Field(default_factory=DetectConfigInput)


def _scale_bbox(bbox: BoundingBoxInput, scale: float) -> tuple[int, int, int, int]:
    return (
        int(round(bbox.x * scale)),
        int(round(bbox.y * scale)),
        max(1, int(round(bbox.w * scale))),
        max(1, int(round(bbox.h * scale))),
    )


@router.post("/extract-features")
def extract_features(request: ExtractFeaturesRequest) -> dict:
    """Extract handcrafted colour, shape, and texture features for a region."""
    img = cv2.imread(request.imagePath)
    if img is None:
        raise HTTPException(status_code=400, detail=f"Unable to read image at {request.imagePath}")

    settings = get_settings()
    prep = ImagePreprocessor(max_dim=settings.max_image_dim).process(img)
    extractor = FeatureExtractor()
    feats = extractor.extract_from_bbox(prep, _scale_bbox(request.bbox, prep.scale))

    return {
        "bbox": feats.bbox,
        "colour": {
            "hsvMean": [round(float(v), 2) for v in feats.colour.hsv_mean],
            "labMean": [round(float(v), 2) for v in feats.colour.lab_mean],
        },
        "shape": {
            "area": round(feats.shape.area, 2),
            "circularity": round(feats.shape.circularity, 4),
            "solidity": round(feats.shape.solidity, 4),
            "aspectRatio": round(feats.shape.aspect_ratio, 4),
        },
        "texture": {
            "lbpBins": len(feats.texture.lbp_hist),
            "hogDim": len(feats.texture.hog_vec),
        },
    }


@router.post("/detect")
def detect_objects(request: DetectRequest) -> dict:
    """Run the 7-step classical CV pipeline to detect and count apples and oranges."""
    t0 = time.perf_counter()
    img = cv2.imread(request.imagePath)
    if img is None:
        raise HTTPException(status_code=400, detail=f"Unable to read image at {request.imagePath}")

    settings = get_settings()
    min_area = request.config.minArea or settings.min_object_area
    sim_thresh = (
        request.config.similarityThreshold
        if request.config.similarityThreshold is not None
        else settings.similarity_threshold
    )

    # Step 1: Image Preprocessing
    prep = ImagePreprocessor(max_dim=settings.max_image_dim).process(img)

    # Step 2: Candidate Region Generation
    generator = CandidateGenerator(min_area=min_area)
    _, initial_contours = generator.generate(prep)

    # Step 3 & 4a: Optional Reference Feature Extraction
    extractor = FeatureExtractor()
    has_refs = request.appleRef is not None and request.orangeRef is not None
    apple_ref = extractor.extract_from_bbox(prep, _scale_bbox(request.appleRef, prep.scale)) if has_refs else None
    orange_ref = extractor.extract_from_bbox(prep, _scale_bbox(request.orangeRef, prep.scale)) if has_refs else None
    expected_area = ((apple_ref.shape.area + orange_ref.shape.area) / 2.0) if has_refs else None

    # Step 5: Touching-Object Separation (only where clusters are detected)
    separator = ObjectSeparator(min_area=min_area)
    contours = separator.separate(prep.enhanced_bgr, initial_contours, expected_area=expected_area)

    # Step 3b: Candidate Feature Extraction
    candidate_features = [extractor.extract_from_contour(prep, c) for c in contours]

    # Step 4b & 6: Reference-Based or Automatic Classical Matching & NMS Duplicate Filtering
    classifier = ReferenceClassifier(similarity_threshold=sim_thresh)
    if has_refs:
        detections = classifier.classify(candidate_features, apple_ref, orange_ref)
    else:
        detections = classifier.classify_auto(candidate_features)

    # Step 7: Annotation
    annotator = DetectionAnnotator()
    annotated_img = annotator.annotate(img, detections, scale=prep.scale)
    out_path = Path(request.outputPath)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), annotated_img)

    inv_scale = 1.0 / prep.scale if prep.scale > 0 else 1.0
    apple_count = sum(1 for d in detections if d.label == "apple")
    orange_count = sum(1 for d in detections if d.label == "orange")
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    return {
        "annotatedPath": str(out_path),
        "totalDetections": len(detections),
        "appleCount": apple_count,
        "orangeCount": orange_count,
        "processingTimeMs": elapsed_ms,
        "detections": [
            {
                "label": d.label,
                "bbox": [int(round(v * inv_scale)) for v in d.bbox],
                "similarity": d.similarity,
                "colourScore": d.colour_score,
                "shapeScore": d.shape_score,
                "textureScore": d.texture_score,
            }
            for d in detections
        ],
    }
