# ConveyorAI System Architecture

## Overview
ConveyorAI separates presentation, orchestration/persistence, and computer vision into three independent services:

1. **Frontend (`http://localhost:5173`)**: React + Vite + Tailwind CSS dashboard communicating with the backend via REST and Socket.IO.
2. **Backend (`http://localhost:5000`)**: Node.js + Express + Prisma ORM + Socket.IO handling file uploads, PostgreSQL persistence, session lifecycle, and ML service orchestration.
3. **ML Service (`http://localhost:8000`)**: Python + FastAPI + OpenCV + Ultralytics YOLO + ByteTrack handling frame extraction, object detection/tracking, unique counting, object speed estimation, and independent optical-flow conveyor belt speed estimation.

## Shared Computer Vision Pipeline
Both **Video Upload Mode** and **Real-Time CCTV Mode** share the same `FrameProcessor` pipeline; only the `FrameReader` source differs (file path vs. RTSP stream).
