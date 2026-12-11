# Classical Computer Vision Architecture

## Overview
The system uses a three-service architecture for reference-based apple and orange detection using **100% classical computer vision** (no deep learning or pretrained weights):

1. **Frontend (`http://localhost:5173`, React + Vite + Tailwind CSS + JavaScript)**:
   - `ImageUploader.jsx`: Validates and uploads photographs (`.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`).
   - `ReferenceSelector.jsx`: Allows interactive bounding-box drawing for one **Apple Reference** and one **Orange Reference**, mapping display coordinates to natural pixel coordinates.
   - `DetectionResults.jsx` & `DetectionCanvas.jsx`: Displays the annotated image, Apple/Orange/Total counts, CPU processing time, and per-object similarity scores (colour, shape, texture).

2. **Backend (`http://localhost:5000`, Node.js + Express + Multer + Axios)**:
   - `POST /api/detection/upload`: Stores uploaded images in `storage/uploads/`.
   - `POST /api/detection/process`: Forwards image path and reference boxes to Python CV service (`POST /api/cv/detect`), saves annotated output in `storage/results/`, and returns structured JSON.
   - `GET /api/detection/:id/results`: Retrieves stored detection results.
   - `GET /api/health`: Reports backend and CV service connectivity.

3. **Classical CV Service (`http://localhost:8000`, Python + FastAPI + OpenCV + NumPy + SciPy + scikit-image)**:
   - **Step 1 — Preprocessing** (`preprocessing/image_preprocessor.py`): Aspect-preserving resize, Gaussian + bilateral denoising, LAB CLAHE contrast enhancement, and HSV/LAB conversion.
   - **Step 2 — Candidate Generation** (`detection/candidate_generator.py`): Adaptive LAB background-distance Otsu thresholding, multi-cue HSV masking, Canny edge closing, morphological filtering, and connected-component extraction.
   - **Step 3 — Touching-Object Separation** (`segmentation/object_separator.py`, `watershed.py`): Applies Distance Transform + Watershed only to oversized/low-solidity candidate clusters, avoiding false splits on thin non-fruit shapes.
   - **Step 4 — Handcrafted Feature Extraction** (`features/`):
     - Colour: Normalized 2D H-S histogram + LAB mean/std (`colour_features.py`).
     - Shape: Area, perimeter, aspect ratio, circularity `C = (4*pi*Area)/Perimeter^2`, solidity, convexity, Hu moments (`shape_features.py`).
     - Texture: Uniform Local Binary Patterns (LBP) + Histogram of Oriented Gradients (HOG) (`texture_features.py`).
   - **Step 5 — Reference Matching & Filtering** (`matching/`): Weighted similarity (`0.50` colour, `0.28` shape, `0.22` texture), shape-validity rejection, similarity thresholding, and IoU-based NMS deduplication.
   - **Step 6 — Annotation** (`visualization/annotator.py`): Renders bounding boxes, class labels, similarity scores, and count summary banner.
