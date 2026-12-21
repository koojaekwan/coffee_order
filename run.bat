@echo off
chcp 65001 >nul
cd /d "%~dp0"

rem Use the existing conda environment (default: fast_api).
rem Override with CONDA_ENV_NAME if needed.
set "ENV_NAME=fast_api"
if defined CONDA_ENV_NAME set "ENV_NAME=%CONDA_ENV_NAME%"

set "PYEXE="
if exist "%USERPROFILE%\miniconda3\envs\%ENV_NAME%\python.exe" set "PYEXE=%USERPROFILE%\miniconda3\envs\%ENV_NAME%\python.exe"
if not defined PYEXE if exist "%USERPROFILE%\anaconda3\envs\%ENV_NAME%\python.exe" set "PYEXE=%USERPROFILE%\anaconda3\envs\%ENV_NAME%\python.exe"
if not defined PYEXE if exist "C:\ProgramData\miniconda3\envs\%ENV_NAME%\python.exe" set "PYEXE=C:\ProgramData\miniconda3\envs\%ENV_NAME%\python.exe"
if not defined PYEXE if exist "C:\ProgramData\anaconda3\envs\%ENV_NAME%\python.exe" set "PYEXE=C:\ProgramData\anaconda3\envs\%ENV_NAME%\python.exe"

if not defined PYEXE (
  echo conda environment "%ENV_NAME%" was not found.
  echo Create it first, for example:
  echo   conda create -n %ENV_NAME% python=3.10
  echo   conda activate %ENV_NAME%
  echo   pip install -r requirements.txt
  pause
  exit /b 1
)

echo Using conda env "%ENV_NAME%": %PYEXE%
echo Installing requirements...
"%PYEXE%" -m pip install -r requirements.txt
if errorlevel 1 goto fail

echo.
echo  ============================================================
echo   CACHI 주문 취합
echo   이 PC:      http://localhost:8501
echo   같은 부서:  http://^<이 PC의 IP^>:8501
echo  ============================================================
echo.
"%PYEXE%" -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
goto :eof

:fail
echo.
echo 설치 중 오류가 발생했습니다. conda env "%ENV_NAME%" 와 requirements.txt 를 확인해 주세요.
pause
