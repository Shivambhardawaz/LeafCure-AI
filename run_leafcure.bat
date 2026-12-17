@echo off
cd /d "%~dp0"
echo =====================================
echo          LeafCure AI Launcher
echo =====================================
if not exist .venv\Scripts\python.exe (
    echo Creating Python 3.11 virtual environment...
    py -3.11 -m venv .venv 2>nul
    if errorlevel 1 (
        if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
            "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" -m venv .venv
        ) else (
            echo Could not create environment. Make sure Python 3.11 is installed.
            pause
            exit /b 1
        )
    )
)
call .venv\Scripts\activate.bat
python -c "import flask, numpy, PIL, tensorflow" >nul 2>&1
if errorlevel 1 (
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Dependency installation failed. Check your internet connection and Python version.
        pause
        exit /b 1
    )
)
python app.py
pause
