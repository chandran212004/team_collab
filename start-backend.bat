@echo off
echo Starting Team Collaboration Backend...
echo.

cd backend
call venv\Scripts\activate
uvicorn app.main:socket_app --reload --host 0.0.0.0 --port 8000

pause
