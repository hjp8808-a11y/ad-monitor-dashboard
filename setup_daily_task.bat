@echo off
setlocal ENABLEEXTENSIONS
chcp 65001 >nul
cd /d "%~dp0"

set "TASK_NAME=AdMonitorDaily"
set "RUN_CMD=%CD%\start_here.bat"

echo [안내] 매일 실행 작업을 등록합니다.
SCHTASKS /Create /F /SC DAILY /ST 09:00 /TN "%TASK_NAME%" /TR "\"%RUN_CMD%\""

if errorlevel 1 (
  echo [오류] 작업 스케줄러 등록에 실패했습니다.
  echo 진단 명령 2개만 먼저 실행해 주세요:
  echo   1^) schtasks /query /tn "%TASK_NAME%"
  echo   2^) whoami
  pause
  exit /b 1
)

echo [완료] 매일 오전 9시 자동 실행 등록 완료: %TASK_NAME%
pause
exit /b 0
