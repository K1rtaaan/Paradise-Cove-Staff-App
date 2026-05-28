@echo off
echo.
echo ================================================
echo  Paradise Cove Staff Dinner App - Setup
echo ================================================
echo.

REM Create venv if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create venv.
        echo Please make sure Python is installed and available as "python".
        pause
        exit /b 1
    )
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing required packages...
pip install -r requirements.txt

echo.
echo ================================================
echo  Setup complete!
echo ================================================
echo.
echo To run the app in the future:
echo     venv\Scripts\activate.bat
echo     streamlit run app.py
echo.
echo Next: Read README.md for Google Sheets setup instructions.
echo.
pause
