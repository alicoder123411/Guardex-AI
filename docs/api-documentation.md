# API Documentation

## Backend Endpoints (`http://localhost:5000`)
- `GET /api/health` — Backend, database, and ML service connectivity status
- `POST /api/videos/upload` — Multipart video upload (`video` field)
- `GET /api/videos` — List uploaded videos
- `GET /api/videos/:id` — Get video details and sessions
- `POST /api/videos/:id/process` — Trigger background ML processing
- `GET /api/videos/:id/status` — Get processing status
- `GET /api/videos/:id/results` — Get processing results
- `DELETE /api/videos/:id` — Delete video files and record
- `POST /api/monitoring/start` — Start RTSP monitoring session
- `POST /api/monitoring/stop` — Stop active RTSP monitoring session
- `GET /api/monitoring/status` — Get active monitoring status
- `GET /api/analytics/summary` — Get aggregated analytics
- `GET /api/sessions` — List monitoring sessions
- `GET /api/sessions/:id` — Get session details

## ML Service Endpoints (`http://localhost:8000`)
- `GET /api/health` — ML service health & YOLO model availability
- `POST /api/ml/process-video` — Schedule background video processing
- `POST /api/ml/live/start` — Start RTSP stream processing
- `POST /api/ml/live/stop` — Stop RTSP stream processing
