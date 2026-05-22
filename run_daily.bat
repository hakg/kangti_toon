@echo off
:: C:\Users\cware\Desktop\imgDev\run_daily.bat
cd /d "C:\Users\cware\Desktop\imgDev"

:: 현재 시간을 로그에 기록
echo ========================================= >> daily_run_log.txt
echo [스케줄러 작동] %date% %time% >> daily_run_log.txt
echo ========================================= >> daily_run_log.txt

:: 가상환경 파이썬을 이용해 자동화 스크립트 실행 및 로그 기록
.venv\Scripts\python.exe -X utf8 local_run.py >> daily_run_log.txt 2>&1

echo [작동 완료] >> daily_run_log.txt
