@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    where py >nul 2>&1
    if errorlevel 1 (
        python -m venv .venv
    ) else (
        py -3 -m venv .venv
    )
)
if not exist .venv\Scripts\python.exe goto error
.venv\Scripts\python.exe -c "import rich, mcp.server.fastmcp" 2>nul
if errorlevel 1 (
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    if errorlevel 1 goto error
)
echo MCP URL: http://127.0.0.1:8001/mcp
.venv\Scripts\python.exe server.py
if not errorlevel 1 exit /b 0
:error
pause
exit /b 1
