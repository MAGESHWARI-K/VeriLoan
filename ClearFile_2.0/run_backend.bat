@echo off
cd /d "%~dp0"
.venv\Scripts\activate
uvicorn backend.main:app --reload --port 8000
pause
