@echo off
echo ========================================
echo   CryptoAI Trading Bot - Starting...
echo ========================================
echo.
echo Starting API Server on port 8000...
start "CryptoAI API" python simple_bot.py
timeout /t 3 /nobreak >nul
echo.
echo Starting Dashboard on port 8501...
start "CryptoAI Dashboard" python -m streamlit run simple_dashboard.py --server.headless true
timeout /t 5 /nobreak >nul
echo.
echo ========================================
echo   Bot Started Successfully!
echo ========================================
echo.
echo API Server:  http://localhost:8000
echo Dashboard:   http://localhost:8501
echo API Docs:    http://localhost:8000/docs
echo.
echo Opening browser in 3 seconds...
timeout /t 3 /nobreak >nul
start http://localhost:8000
start http://localhost:8501
echo.
echo Press any key to close this window...
pause >nul
