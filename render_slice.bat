@echo off
setlocal
cd /d "%~dp0"

if not exist logs mkdir logs
if not exist media_output\minimalist_shorts mkdir media_output\minimalist_shorts

echo ============================================================ > logs\slice_001.log
echo VERTICAL SLICE RENDER (9 shots, 36s, 60 FPS, 1080x1920) >> logs\slice_001.log
echo Started: %DATE% %TIME% >> logs\slice_001.log
echo ============================================================ >> logs\slice_001.log

echo [1/3] Rendering Vertical Slice (9 shots, 36s, 60 fps, 1080x1920)...
echo [1/3] Rendering Vertical Slice (9 shots, 36s, 60 fps, 1080x1920)... >> logs\slice_001.log
python scripts\minimalist_shorts_engine\animation_renderer_60fps.py --clean-cache >> logs\slice_001.log 2>&1
python scripts\minimalist_shorts_engine\animation_renderer_60fps.py --no-cache --shots shot_00,shot_05,shot_18,shot_19,shot_20,shot_24,shot_32,shot_33,shot_41 --out media_output\minimalist_shorts\vertical_slice_60fps.mp4 >> logs\slice_001.log 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Render failed! See logs\slice_001.log
    exit /b %ERRORLEVEL%
)

echo [2/3] Running Comprehensive QA Check (Video 60fps + Audio EBU R128)...
echo [2/3] Running Comprehensive QA Check... >> logs\slice_001.log
python scripts\minimalist_shorts_engine\qa_check.py media_output\minimalist_shorts\vertical_slice_60fps.mp4 >> logs\slice_001.log 2>&1

echo [3/3] Encoding Lightweight Review Copy (540x960, 30fps, under 15MB)...
echo [3/3] Encoding Lightweight Review Copy... >> logs\slice_001.log
ffmpeg -y -i media_output\minimalist_shorts\vertical_slice_60fps.mp4 -vf "scale=540:960" -r 30 -c:v libx264 -crf 24 -preset fast -c:a aac -b:a 128k -movflags +faststart media_output\minimalist_shorts\vertical_slice_review_30fps.mp4 >> logs\slice_001.log 2>&1

echo ============================================================ >> logs\slice_001.log
echo Completed: %DATE% %TIME% >> logs\slice_001.log
echo ============================================================ >> logs\slice_001.log

echo [SUCCESS] Vertical slice render and review copy complete!
echo Full File:   media_output\minimalist_shorts\vertical_slice_60fps.mp4
echo Review File: media_output\minimalist_shorts\vertical_slice_review_30fps.mp4
echo Log File:    logs\slice_001.log
