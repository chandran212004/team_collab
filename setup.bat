@echo off
echo ========================================
echo Team Collaboration App - Setup Script
echo ========================================
echo.

echo [1/4] Setting up Backend...
cd backend

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo [2/4] Backend setup complete!
echo.
echo IMPORTANT: Please update backend\.env with your MySQL credentials
echo Then run: python create_sample_data.py
echo.

cd ..

echo [3/4] Setting up Frontend...
cd frontend

echo Installing Node dependencies...
call npm install

echo.
echo [4/4] Frontend setup complete!
echo.

cd ..

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next Steps:
echo 1. Create MySQL database: CREATE DATABASE team_collab_app;
echo 2. Update backend\.env with your MySQL password
echo 3. Run: cd backend ^&^& venv\Scripts\activate ^&^& python create_sample_data.py
echo 4. Start backend: cd backend ^&^& venv\Scripts\activate ^&^& uvicorn app.main:app --reload
echo 5. Start frontend (new terminal): cd frontend ^&^& npm run dev
echo.
echo Access the app at: http://localhost:3000
echo API docs at: http://localhost:8000/api/docs
echo.
pause
