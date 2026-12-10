# Testing Guide

## ML Service Unit Tests
```bash
cd ml-service
.venv\Scripts\pytest
```

## Frontend Production Build Check
```bash
cd frontend
npm run build
```

## Health Endpoints
- Backend: `GET http://localhost:5000/api/health`
- ML Service: `GET http://localhost:8000/api/health`
