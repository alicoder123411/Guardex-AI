# Classical Computer Vision Object Detection (Apples & Oranges)

A classical computer vision web application for detecting, classifying, and counting **apples** and **oranges** from a single photograph using **handcrafted features and reference-based matching** — with **zero deep learning, zero YOLO/Ultralytics, and zero pretrained models**.

## Services & Ports

- **Frontend (`http://localhost:5173`)**: React.js, JavaScript (ES6+), Vite, Tailwind CSS, Axios, Lucide React.
- **Backend (`http://localhost:5000`)**: Node.js, Express.js, Multer, Axios, CORS.
- **Classical CV Service (`http://localhost:8000`)**: Python, FastAPI, OpenCV, NumPy, SciPy, scikit-image, Pillow.

## Classical CV Pipeline

1. **Preprocessing** (`ml-service/app/preprocessing/image_preprocessor.py`): Image validation, aspect-preserving resize, Gaussian/bilateral denoising, LAB CLAHE contrast enhancement, HSV/LAB conversion.
2. **Candidate Generation** (`ml-service/app/detection/candidate_generator.py`): Adaptive LAB background-distance Otsu thresholding, multi-cue HSV segmentation, Canny edge closing, morphology, and connected components.
3. **Touching-Object Segmentation** (`ml-service/app/segmentation/object_separator.py`, `watershed.py`): Selective Distance Transform + Watershed splitting for touching fruit clusters.
4. **Handcrafted Feature Extraction** (`ml-service/app/features/`): HSV/LAB colour histograms & statistics, geometric shape descriptors (area, perimeter, aspect ratio, circularity, solidity, convexity, Hu moments), and LBP + HOG texture descriptors.
5. **Reference-Based Matching** (`ml-service/app/matching/`): Weighted colour/shape/texture similarity against user-selected Apple and Orange reference boxes, shape validation, and IoU NMS duplicate removal.
6. **Annotation** (`ml-service/app/visualization/annotator.py`): Draws bounding boxes, class labels, similarity scores, and object counts.

## Quick Start

1. **Classical CV Service (`http://localhost:8000`)**:
   ```powershell
   cd ml-service
   .\.venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
2. **Backend (`http://localhost:5000`)**:
   ```powershell
   cd backend
   npm run dev
   ```
3. **Frontend (`http://localhost:5173`)**:
   ```powershell
   cd frontend
   npm run dev
   ```

## Documentation

- [Classical CV Architecture](docs/CLASSICAL_CV_ARCHITECTURE.md)
- [Model Compliance Report](docs/MODEL_COMPLIANCE.md)
