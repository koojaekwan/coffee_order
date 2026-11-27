@echo off
chcp 65001 >nul
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto run

echo [1/2] 처음 실행이라 가상환경과 패키지를 준비합니다...
set "PYEXE="

where py >nul 2>nul
if not errorlevel 1 set "PYEXE=py -3"

if not defined PYEXE (
  if exist "%USERPROFILE%\miniconda3\python.exe" set "PYEXE=%USERPROFILE%\miniconda3\python.exe"
)

if not defined PYEXE (
  python --version >nul 2>nul
  if not errorlevel 1 set "PYEXE=python"
)

if not defined PYEXE (
  echo Python 3.9 이상이 필요합니다. https://www.python.org/downloads/ 에서 설치해 주세요.
  pause
  exit /b 1
)

%PYEXE% -m venv .venv
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail

:run
echo.
echo  ============================================================
echo   CACHI 주문 취합
echo   이 PC:      http://localhost:8501
echo   같은 부서:  http://^<이 PC의 IP^>:8501
echo  ============================================================
echo.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
goto :eof

:fail
echo.
echo 설치 중 오류가 발생했습니다. Python 3.9 이상이 설치되어 있는지 확인해 주세요.
pause
