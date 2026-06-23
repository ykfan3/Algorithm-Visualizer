# Backend

FastAPI backend for the algorithm process visualization system.

## Run

```powershell
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

## Core APIs

- `GET /api/health`
- `GET /api/algorithms`
- `GET /api/algorithms/{algorithm_id}`
- `POST /api/algorithms/{algorithm_id}/steps`
- `POST /api/algorithms/{algorithm_id}/random-input`
- `POST /api/algorithms/{algorithm_id}/tests/{test_id}/run`
