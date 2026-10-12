@echo off
setlocal
cd /d "%~dp0"

if not exist logs mkdir logs
if not exist media_output\minimalist_shorts mkdir media_output\minimalist_shorts

echo ============================================================ > logs\film_001.log
echo FULL FILM RENDER (165s, 60 FPS, 1080x1920) >> logs\film_001.log
echo Started: %DATE% %TIME% >> logs\film_001.log
echo ============================================================ >> logs\film_001.log

echo [1/3] Rendering Full 165s Film (60 fps, 1080x1920)...
echo [1/3] Rendering Full 165s Film (60 fps, 1080x1920)... >> logs\film_001.log
python scripts\minimalist_shorts_engine\animation_renderer_60fps.py --clean-cache >> logs\film_001.log 2>&1
python scripts\minimalist_shorts_engine\animation_renderer_60fps.py --out media_output\minimalist_shorts\long_film_165s_60fps.mp4 >> logs\film_001.log 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Render failed! See logs\film_001.log
    exit /b %ERRORLEVEL%
)

echo [2/3] Running Comprehensive QA Check (Video 60fps + Audio EBU R128)...
echo [2/3] Running Comprehensive QA Check... >> logs\film_001.log
python scripts\minimalist_shorts_engine\qa_check.py media_output\minimalist_shorts\long_film_165s_60fps.mp4 >> logs\film_001.log 2>&1

echo [3/3] Encoding Lightweight Review Copy (540x960, 30fps, under 15MB)...
echo [3/3] Encoding Lightweight Review Copy... >> logs\film_001.log
ffmpeg -y -i media_output\minimalist_shorts\long_film_165s_60fps.mp4 -vf "scale=540:960" -r 30 -c:v libx264 -crf 26 -preset fast -c:a aac -b:a 128k -movflags +faststart media_output\minimalist_shorts\long_film_review_30fps.mp4 >> logs\film_001.log 2>&1

echo ============================================================ >> logs\film_001.log
echo Completed: %DATE% %TIME% >> logs\film_001.log
echo ============================================================ >> logs\film_001.log

echo [SUCCESS] Full film render and review copy complete!
echo Full File:   media_output\minimalist_shorts\long_film_165s_60fps.mp4
echo Review File: media_output\minimalist_shorts\long_film_review_30fps.mp4
echo Log File:    logs\film_001.log
