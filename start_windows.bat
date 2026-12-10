@echo off
cd /d "%~dp0"
where ollama >nul 2>nul || (echo Install Ollama from https://ollama.com/download & pause & exit /b 1)
ollama pull qwen2.5:3b || (pause & exit /b 1)
py -m venv .venv || (pause & exit /b 1)
.venv\Scripts\python -m pip install -r requirements.txt || (pause & exit /b 1)
start "" http://127.0.0.1:8000
.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
pause
