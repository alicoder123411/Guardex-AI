# Model Compliance Verification Report

## 1. Technologies Used
- **Frontend**: React 19, Vite 6, Tailwind CSS 4, JavaScript (JSX), Axios, Lucide React (no TypeScript).
- **Backend**: Node.js, Express 4, Multer, Axios, CORS, dotenv, uuid (JavaScript).
- **CV Service**: Python 3.12, FastAPI, Uvicorn, Pydantic, OpenCV (`opencv-python`), NumPy, SciPy, scikit-image, Pillow, pytest.

## 2. Technologies Explicitly Excluded
- **Object Detectors**: YOLO, Ultralytics (`YOLOv5`–`YOLO26`), SSD, Faster R-CNN, Mask R-CNN, DETR, Grounding DINO, OWL-ViT.
- **Segmentation / Vision-Language / Feature Extractors**: SAM, CLIP, ResNet, MobileNet, or any pretrained neural network.
- **Deep Learning Frameworks & Runtimes**: PyTorch (`torch`, `torchvision`), TensorFlow, ONNX Runtime, `huggingface_hub`, `lap`.
- **External Inference APIs**: None used.

## 3. Classical CV Pipeline Summary
Detection is performed entirely from handcrafted mathematical and morphological features computed directly from the uploaded image:
1. LAB CLAHE contrast enhancement + Gaussian/bilateral denoising.
2. Multi-cue LAB background-distance Otsu + HSV + Canny morphological candidate segmentation.
3. Selective Distance Transform + Watershed separation for touching clusters.
4. Handcrafted HSV/LAB colour, geometric/Hu-moment shape, and LBP/HOG texture descriptors.
5. Weighted feature-distance matching against user-selected Apple and Orange reference regions, with shape validation and IoU NMS duplicate removal.

## 4. Python Dependencies (`ml-service/requirements.txt`)
`fastapi`, `uvicorn[standard]`, `pydantic`, `pydantic-settings`, `python-dotenv`, `python-multipart`, `opencv-python`, `numpy`, `scipy`, `scikit-image`, `Pillow`, `httpx`, `pytest`.

## 5. Pretrained Weights Verification
- Repository scan for `*.pt, *.pth, *.onnx, *.pb, *.tflite, *.bin, *.safetensors` (excluding `.venv`, `node_modules`, `.git`): **0 files found**.
- Repository-wide regex audit across `ml-service/`, `backend/`, `frontend/`, and `docker-compose.yml` for prohibited libraries/models: **0 prohibited imports or model references found**.
- `ml-service/.venv` `pip list`: Confirmed `ultralytics`, `torch`, `torchvision`, `openai-clip`, `lap`, `huggingface_hub`, and `imageio-ffmpeg` are uninstalled.

## 6. Observed Test Results (`ml-service/tests/test_classical_cv.py`)
All **11/11 tests** passed on CPU in `10.05s`:
- **Separated apples (5) & oranges (4)**: `5/5` apples, `4/4` oranges, `9/9` total (`418.4 ms`).
- **Touching apples (2)**: `2/2` apples, `1/1` orange (`164.0 ms`).
- **Touching oranges (2)**: `1/1` apple, `2/2` oranges (`160.8 ms`).
- **Red + green apples**: `1/2` apples, `1/1` orange (`139.3 ms`) — *see Limitations*.
- **Orange shades (3)**: `1/1` apple, `3/3` oranges (`162.4 ms`).
- **Uneven lighting**: `2/2` apples, `1/1` orange (`146.5 ms`).
- **Cast shadows**: `1/1` apple, `1/1` orange (`156.7 ms`).
- **Partial occlusion**: `2/2` apples, `1/1` orange (`132.3 ms`).
- **Cluttered background**: `1/1` apple, `1/1` orange, `2/2` total (`240.4 ms`).
- **Same-color elongated distractor**: `1/1` apple, `1/1` orange, `2/2` total (`133.1 ms`).
- **FastAPI endpoints (`/api/health`, `/api/cv/extract-features`, `/api/cv/detect`)**: `200 OK`, `pretrainedModelsUsed: false`.

## 7. Known Limitations
1. **Single reference per class**: When only a *red* apple reference is selected, a *green* apple in the same image has low colour similarity to the red reference and may not be matched (`1/2` in Test 04). Supporting multiple references per class would resolve mixed-variety scenes.
2. **Heavy background clutter with identical fruit colours**: While neutral clutter and non-fruit shapes are rejected, a circular background object with the exact same hue/texture as an apple or orange can still be matched.
3. **Severe occlusion (>40%)**: Heavy overlap that drastically reduces circularity (`< 0.45`) or solidity (`< 0.72`) can be rejected by the shape validator.
