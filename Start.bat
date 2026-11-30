@echo off
cd /d "%~dp0"
set "PY_CMD="
for /d %%w in ("portable_python\WPy*") do (
    for /d %%p in ("%%w\python*") do (
        if exist "%%p\python.exe" set "PY_CMD=%%p\python.exe"
    )
)
if not defined PY_CMD if exist "portable_python\python\python.exe" set "PY_CMD=portable_python\python\python.exe"
if not defined PY_CMD (
    where py >nul 2>nul && set "PY_CMD=py"
)
if not defined PY_CMD set "PY_CMD=python"
echo Using: %PY_CMD%
"%PY_CMD%" -c "import streamlit, cv2, pandas, altair" 2>nul || (
    echo Installing packages into Portable Python... Please wait 1-2 mins...
    "%PY_CMD%" -m pip install streamlit opencv-python pandas altair
)
"%PY_CMD%" -m streamlit run app.py --browser.gatherUsageStats false
pause
