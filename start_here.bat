@echo off
setlocal ENABLEEXTENSIONS
chcp 65001 >nul

REM ----------------------------------------
REM Non-developer friendly launcher (Windows)
REM - Reuses existing .venv
REM - Safe overwrite style (no destructive ops)
REM ----------------------------------------

cd /d "%~dp0"

echo [1/4] 작업 폴더 확인...
echo 현재 위치: %CD%

if not exist ".venv\Scripts\python.exe" (
  echo.
  echo [오류] .venv 가상환경을 찾지 못했습니다.
  echo 아래 2개 진단 명령만 먼저 실행해 주세요:
  echo   1^) where python
  echo   2^) dir .venv\Scripts
  pause
  exit /b 1
)

echo [2/4] 가상환경 Python 확인...
".venv\Scripts\python.exe" --version
if errorlevel 1 (
  echo.
  echo [오류] .venv Python 실행에 실패했습니다.
  echo 아래 2개 진단 명령만 먼저 실행해 주세요:
  echo   1^) .venv\Scripts\python.exe --version
  echo   2^) dir .venv\Scripts
  pause
  exit /b 1
)

echo [3/4] 필수 파일 확인...
if exist "main.py" (
  set "ENTRY=main.py"
) else if exist "app.py" (
  set "ENTRY=app.py"
) else if exist "run.py" (
  set "ENTRY=run.py"
) else (
  echo.
  echo [오류] 실행할 파일을 찾지 못했습니다. (main.py / app.py / run.py)
  echo 아래 2개 진단 명령만 먼저 실행해 주세요:
  echo   1^) dir *.py
  echo   2^) type start_here.bat
  pause
  exit /b 1
)

echo [4/4] 실행 시작: %ENTRY%
echo ----------------------------------------
".venv\Scripts\python.exe" "%ENTRY%"
set "EXITCODE=%ERRORLEVEL%"
echo ----------------------------------------
echo 종료 코드: %EXITCODE%

if not "%EXITCODE%"=="0" (
  echo.
  echo [안내] 오류가 발생했습니다. 아래 2개 진단 명령 결과를 공유해 주세요:
  echo   1^) .venv\Scripts\python.exe "%ENTRY%"
  echo   2^) .venv\Scripts\python.exe -m pip list
)

pause
exit /b %EXITCODE%
