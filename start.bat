@echo off
setlocal

for /f "delims=" %%i in ('where python') do (
    set "SYSTEM_PYTHON=%%i"
    goto :python_found
)

:python_found
if not exist logs mkdir logs
if not exist output mkdir output

if not exist .venv (
    "%SYSTEM_PYTHON%" -m venv --system-site-packages .venv
)

call .venv\Scripts\activate.bat
set "RUN_WITH_SYSTEM_PYTHON=0"

python -c "import cv2, mediapipe, numpy" >nul 2>&1
if errorlevel 1 (
    "%SYSTEM_PYTHON%" -c "import cv2, mediapipe, numpy" >nul 2>&1
    if errorlevel 1 (
        python -m pip install --upgrade pip
        python -m pip install -r requirements.txt
        if errorlevel 1 (
            echo Gagal menginstall dependency.
            exit /b 1
        )
    ) else (
        set "RUN_WITH_SYSTEM_PYTHON=1"
    )
)

if "%RUN_WITH_SYSTEM_PYTHON%"=="1" (
    "%SYSTEM_PYTHON%" app.py
) else (
    python app.py
)
