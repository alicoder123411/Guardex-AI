# API Contracts: Node.js Backend <-> Python ML Service

## 1. Health Check
- `GET http://localhost:8000/api/health`
- Response `200 OK`:
```json
{
  "status": "ok",
  "service": "conveyor-ai-ml-service",
  "modelConfigured": "models/yolo26n.pt",
  "modelAvailable": false,
  "modelResolvedPath": "models/yolo26n.pt"
}
```

## 2. Process Recorded Video
- `POST http://localhost:8000/api/ml/process-video`
- Request:
```json
{
  "videoId": "uuid",
  "sessionId": "uuid",
  "inputPath": "/abs/path/to/original.mp4",
  "outputPath": "/abs/path/to/processed.mp4",
  "options": {}
}
```
- Response `202 Accepted`:
```json
{
  "accepted": true,
  "videoId": "uuid",
  "sessionId": "uuid",
  "status": "processing",
  "message": "Video processing scheduled."
}
```

## 3. Start Live RTSP Monitoring
- `POST http://localhost:8000/api/ml/live/start`
- Request:
```json
{
  "sessionId": "uuid",
  "rtspUrl": "rtsp://camera-host:554/stream",
  "config": {}
}
```

## 4. Stop Live RTSP Monitoring
- `POST http://localhost:8000/api/ml/live/stop`
- Request:
```json
{
  "sessionId": "uuid"
}
```
