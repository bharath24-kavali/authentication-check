@echo off
echo Starting Credential Stuffing Prevention System...

echo Starting Backend Server on http://127.0.0.1:8000...
start "Backend (FastAPI)" cmd /k "cd backend && .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo Starting Frontend Server on http://localhost:5173...
start "Frontend (Vite)" cmd /k "cd frontend && npm run dev"

echo.
echo All services launched!
echo Frontend:     http://localhost:5173
echo Backend API:  http://127.0.0.1:8000
echo Swagger Docs: http://127.0.0.1:8000/docs
