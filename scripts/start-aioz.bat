@echo off
REM Start AIOZ DePIN Monitoring Exporters
set EXPORTERS_DIR=%~dp0..\exporters

cd /d "%EXPORTERS_DIR%"
echo Starting AIOZ Node Exporter (port 9654)...
start "" /B py aioz-exporter.py
echo Starting AIOZ Price Exporter (port 9653)...
start "" /B py aioz-price-exporter.py

echo.
echo  AIOZ Node Metrics:   http://localhost:9654/metrics
echo  AIOZ Price Metrics:  http://localhost:9653/metrics
echo  AIOZ Dashboard:      http://localhost:3000/d/aioz-monitor
pause
