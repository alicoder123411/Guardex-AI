# Guardex AI — Conveyor Belt Monitoring & Object Tracking System

An AI-powered computer vision system for monitoring objects moving on a conveyor belt. It counts unique boxes/objects, estimates individual object speeds (`m/s`), and estimates conveyor belt speed (`m/s`) across both **Video Upload Mode** and **Real-Time CCTV (RTSP) Mode**.

## Machine Learning Architecture

- **Custom-Built CV & Counting Pipeline**: We built our own modular computer vision pipeline in `ml-service/` combining YOLO object detection, Ultralytics ByteTrack multi-object tracking, unique-ID / virtual-line counting with ID-switch merging and stationary-background filtering, pixel-to-world calibration, and speed smoothing (plus `ml-service/scripts/train_yolo.py` for custom fine-tuning).
- **Pretrained Belt Speed Model**: For calculating the speed of the conveyor belt in the video, we use the pretrained **RAFT Small** (`torchvision.models.optical_flow.raft_small`, `Raft_Small_Weights.DEFAULT`) deep optical flow model restricted to the exposed conveyor belt ROI.

## Services & Ports

- **Frontend** (`http://localhost:5173`): React, JavaScript (ES6+), Vite, Tailwind CSS, React Router, Axios, Socket.IO Client, Recharts, Lucide React.
- **Backend** (`http://localhost:5000`): Node.js, Express.js, Prisma ORM (with PostgreSQL or local JSON cache mode), Socket.IO, Multer, Axios.
- **ML Service** (`http://localhost:8000`): Python, FastAPI, OpenCV, Ultralytics YOLO, ByteTrack, PyTorch / Torchvision (`raft_small`), NumPy, Pydantic, FFmpeg (`imageio-ffmpeg`).

## Complete Project Structure

```text
conveyor-ai-monitoring/
├── .gitignore
├── README.md
├── docker-compose.yml
├── shared/
│   ├── event-types.js
│   └── api-contracts.md
├── docs/
│   ├── architecture.md
│   ├── api-documentation.md
│   └── testing-guide.md
├── frontend/
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── public/
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       ├── index.css
│       ├── assets/
│       │   ├── images/
│       │   └── icons/
│       ├── components/
│       │   ├── common/
│       │   │   ├── Loader.jsx
│       │   │   ├── Navbar.jsx
│       │   │   ├── Sidebar.jsx
│       │   │   └── StatusBadge.jsx
│       │   ├── dashboard/
│       │   │   ├── BeltSpeedCard.jsx
│       │   │   ├── MetricCard.jsx
│       │   │   ├── ObjectCountCard.jsx
│       │   │   ├── ObjectSpeedCard.jsx
│       │   │   └── SpeedChart.jsx
│       │   ├── video/
│       │   │   ├── ProcessingProgress.jsx
│       │   │   ├── VideoPlayer.jsx
│       │   │   ├── VideoResults.jsx
│       │   │   └── VideoUploader.jsx
│       │   ├── monitoring/
│       │   │   ├── DetectionOverlay.jsx
│       │   │   ├── LiveCamera.jsx
│       │   │   ├── LiveMetrics.jsx
│       │   │   └── TrackingTable.jsx
│       │   └── charts/
│       │       ├── BeltSpeedChart.jsx
│       │       └── ObjectSpeedChart.jsx
│       ├── context/
│       │   └── MonitoringContext.jsx
│       ├── hooks/
│       │   ├── useMonitoring.js
│       │   ├── useSocket.js
│       │   └── useVideoUpload.js
│       ├── pages/
│       │   ├── Analytics.jsx
│       │   ├── Dashboard.jsx
│       │   ├── History.jsx
│       │   ├── LiveMonitoring.jsx
│       │   └── VideoUpload.jsx
│       ├── services/
│       │   ├── api.js
│       │   ├── monitoringService.js
│       │   ├── socketService.js
│       │   └── videoService.js
│       └── utils/
│           ├── formatSpeed.js
│           └── formatTime.js
├── backend/
│   ├── .env.example
│   ├── package.json
│   ├── prisma/
│   │   └── schema.prisma
│   ├── uploads/
│   │   ├── original/
│   │   └── processed/
│   └── src/
│       ├── app.js
│       ├── server.js
│       ├── config/
│       │   ├── database.js
│       │   └── environment.js
│       ├── controllers/
│       │   ├── analytics.controller.js
│       │   ├── monitoring.controller.js
│       │   ├── session.controller.js
│       │   └── video.controller.js
│       ├── middleware/
│       │   ├── error.middleware.js
│       │   ├── upload.middleware.js
│       │   └── validation.middleware.js
│       ├── models/
│       │   ├── detection.model.js
│       │   ├── session.model.js
│       │   └── video.model.js
│       ├── routes/
│       │   ├── analytics.routes.js
│       │   ├── monitoring.routes.js
│       │   ├── session.routes.js
│       │   └── video.routes.js
│       ├── services/
│       │   ├── analytics.service.js
│       │   ├── ml.service.js
│       │   ├── monitoring.service.js
│       │   └── video.service.js
│       ├── sockets/
│       │   ├── monitoring.socket.js
│       │   └── socket.js
│       └── utils/
│           ├── cacheStore.js
│           ├── fileManager.js
│           └── responseHandler.js
└── ml-service/
    ├── .env.example
    ├── requirements.txt
    ├── models/
    ├── scripts/
    │   └── train_yolo.py
    ├── tests/
    │   ├── test_counting.py
    │   ├── test_detection.py
    │   ├── test_speed.py
    │   └── test_tracking.py
    └── app/
        ├── main.py
        ├── api/
        │   ├── health_routes.py
        │   ├── live_routes.py
        │   └── video_routes.py
        ├── config/
        │   ├── model_config.py
        │   └── settings.py
        ├── conveyor/
        │   ├── belt_detector.py
        │   ├── belt_monitor.py
        │   └── optical_flow.py
        ├── counting/
        │   ├── counting_line.py
        │   ├── counting_manager.py
        │   └── object_counter.py
        ├── detection/
        │   ├── class_filter.py
        │   ├── detection_processor.py
        │   └── yolo_detector.py
        ├── pipeline/
        │   ├── frame_processor.py
        │   ├── live_pipeline.py
        │   └── video_pipeline.py
        ├── schemas/
        │   ├── metrics_schema.py
        │   └── video_schema.py
        ├── speed/
        │   ├── belt_speed.py
        │   ├── object_speed.py
        │   ├── pixel_calibration.py
        │   └── speed_smoother.py
        ├── streaming/
        │   ├── frame_reader.py
        │   └── stream_manager.py
        ├── tracking/
        │   ├── byte_tracker.py
        │   ├── track_history.py
        │   └── track_manager.py
        └── utils/
            ├── metrics.py
            ├── video_utils.py
            └── visualization.py
```

## Quick Start

1. **ML Service (`http://localhost:8000`)**:
   ```bash
   cd ml-service
   .venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
2. **Backend (`http://localhost:5000`)**:
   ```bash
   cd backend
   npm run dev
   ```
3. **Frontend (`http://localhost:5173`)**:
   ```bash
   cd frontend
   npm run dev
   ```

See [docs/architecture.md](docs/architecture.md), [docs/api-documentation.md](docs/api-documentation.md), and [docs/testing-guide.md](docs/testing-guide.md) for more details.
