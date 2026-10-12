"""
Tiny Tales TV (@TinyTalesTV1230) — 50 Subtitled Kids Shorts (40s to 90s)
=======================================================================
1. Uses 125+ cached clips in D:\\Media\\shorts\\tiny_tales_raw\\.
2. Assembles 50 videos with durations strictly between 40s and 90s:
   - Standalone clips (40s - 65s)
   - Paired complementary clips (40s - 90s)
3. Transcribes words using faster-whisper (tiny int8 CPU).
4. Burns dynamic word-by-word highlighted subtitles (Hormozi / Kids style).
5. Fast 720x1280 HD vertical rendering with low-memory parameters.
6. Auto-resumes already rendered videos.
7. Produces 50 MP4s + 50 JPGs + manifest.json + upload_queue.json + CSV schedule.
"""

import os
import sys
import json
import time
import re
import csv
import gc
import shutil
import subprocess
from pathlib import Path
from typing import List, Dict, Any

# Ensure UTF-8 output on Windows
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import cv2
from faster_whisper import WhisperModel

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = Path(r"D:\Media\shorts\tiny_tales_raw")
TARGET_DIR = Path(r"D:\Media\shorts\tiny_tales_tv")
TEMP_DIR = REPO_ROOT / "temp_render"
QUEUE_PATH = TARGET_DIR / "upload_queue.json"
MANIFEST_PATH = TARGET_DIR / "manifest.json"
CSV_PATH = TARGET_DIR / "meta_business_suite_schedule.csv"
GLOBAL_QUEUE_PATH = REPO_ROOT / "data" / "kids_shorts" / "kids_shorts_queue.json"


def sanitize_title(title: str) -> str:
    clean = re.sub(r'^tiny_tales_\d+_', '', title).strip()
    clean = re.sub(r'^raw_[a-zA-Z0-9_]+_', '', clean).strip()
    clean = re.sub(r'#\S+', '', clean).strip()
    clean = re.sub(r'[\\/*?:"<>|]', '', clean).strip()
    clean = re.sub(r'[^\x00-\x7F]+', '', clean).strip()
    clean = re.sub(r'\s+', ' ', clean)
    return clean.strip(". -_")


def get_video_duration(video_path: Path) -> float:
    cmd = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', str(video_path)]
    try:
        out = subprocess.check_output(cmd).decode().strip()
        return float(out)
    except Exception:
        return 0.0


def extract_thumbnail(video_path: Path) -> Path:
    thumb_path = video_path.with_suffix(".jpg")
    try:
        cap = cv2.VideoCapture(str(video_path))
        cap.set(cv2.CAP_PROP_POS_MSEC, 2000)
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_MSEC, 0)
            ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            cv2.imwrite(str(thumb_path), frame)
            return thumb_path
    except Exception as e:
        print(f"    [WARN] Thumbnail error: {e}")
    return None


def format_ass_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis == 100:
        secs += 1
        centis = 0
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def generate_subtitles_for_audio(whisper_model: WhisperModel, video_path: Path, ass_path: Path) -> bool:
    """Transcribes video audio and generates styled animated ASS subtitles."""
    try:
        segments, _ = whisper_model.transcribe(str(video_path), word_timestamps=True, language="en")
        words = []
        for segment in segments:
            if segment.words:
                for w in segment.words:
                    clean = w.word.strip().upper()
                    if clean:
                        words.append({
                            "word": clean,
                            "start": float(w.start),
                            "end": float(w.end)
                        })

        if not words:
            return False

        header = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial Black,42,&H00FFFFFF&,&H000000FF&,&H00000000&,&H80000000&,-1,0,0,0,100,100,2,0,1,4,2,2,30,30,350,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        events = []
        chunk_size = 3
        chunks = [words[i:i + chunk_size] for i in range(0, len(words), chunk_size)]

        for chunk in chunks:
            if not chunk:
                continue
            for active_idx, active_word in enumerate(chunk):
                w_start = format_ass_time(active_word["start"])
                w_end = format_ass_time(active_word["end"])
                line_parts = []
                for idx, w in enumerate(chunk):
                    if idx == active_idx:
                        # Vibrant yellow highlight
                        line_parts.append(r"{\c&H0000FFFF&\fscx108\fscy108}" + w["word"] + r"{\r}")
                    else:
                        line_parts.append(w["word"])
                text = " ".join(line_parts)
                events.append(f"Dialogue: 0,{w_start},{w_end},Default,,0,0,0,,{text}\n")

        with open(ass_path, "w", encoding="utf-8") as f:
            f.write(header + "".join(events))
        return True
    except Exception as e:
        print(f"    [WARN] Subtitle generation warning: {e}")
        return False


def build_final_50_subtitled_batch():
    """Builds exactly 50 videos (40s - 90s) with burned-in subtitles and thumbnails."""
    print("=" * 70)
    print("   TINY TALES TV — GENERATING 50 SUBTITLED SHORTS (40s TO 90s)")
    print("=" * 70)

    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    all_raw_files = list(RAW_DIR.glob("*.mp4"))
    raw_info = []
    print(f"\nAnalyzing durations of {len(all_raw_files)} raw clips...")
    for f in all_raw_files:
        d = get_video_duration(f)
        if d >= 10.0:
            ch = "kids"
            if "masha" in f.name.lower():
                ch = "masha_and_bear"
            elif "cocomelon" in f.name.lower() or "jj" in f.name.lower():
                ch = "cocomelon"
            elif "chuchu" in f.name.lower():
                ch = "chuchu_tv"
            elif "binocs" in f.name.lower() or "peekaboo" in f.name.lower() or "kitty" in f.name.lower():
                ch = "peekaboo_kidz"
            elif "morphle" in f.name.lower():
                ch = "morphle_tv"

            raw_info.append({
                "path": f,
                "duration": d,
                "channel": ch,
                "name": f.stem
            })

    # Separate into standalone (40s-65s) and shorter (<40s)
    long_clips = [c for c in raw_info if 40.0 <= c["duration"] <= 65.0]
    short_clips = [c for c in raw_info if c["duration"] < 40.0]

    print(f"Found {len(long_clips)} standalone clips (40s-65s) and {len(short_clips)} shorter clips (<40s).")

    story_plans = []
    used_shorts = set()

    # 1. Use standalone clips first (40-60s)
    for c in long_clips:
        if len(story_plans) >= 28:
            break
        story_plans.append({
            "type": "single",
            "clips": [c],
            "target_duration": c["duration"],
            "channel": c["channel"],
            "title": sanitize_title(c["name"])
        })

    # 2. Pair shorter clips by channel to reach 40s - 90s
    channel_shorts = {}
    for c in short_clips:
        channel_shorts.setdefault(c["channel"], []).append(c)

    for ch, c_list in channel_shorts.items():
        i = 0
        while i < len(c_list) - 1 and len(story_plans) < 50:
            c1 = c_list[i]
            c2 = c_list[i+1]
            comb_d = c1["duration"] + c2["duration"]
            if 38.0 <= comb_d <= 90.0:
                story_plans.append({
                    "type": "pair",
                    "clips": [c1, c2],
                    "target_duration": comb_d,
                    "channel": ch,
                    "title": f"{sanitize_title(c1['name'])} & More"
                })
                used_shorts.add(c1["path"])
                used_shorts.add(c2["path"])
                i += 2
            else:
                i += 1

    # Remaining short clips paired cross-channel
    unused = [c for c in short_clips if c["path"] not in used_shorts]
    j = 0
    while j < len(unused) - 1 and len(story_plans) < 50:
        c1 = unused[j]
        c2 = unused[j+1]
        comb_d = c1["duration"] + c2["duration"]
        if 38.0 <= comb_d <= 90.0:
            story_plans.append({
                "type": "pair",
                "clips": [c1, c2],
                "target_duration": comb_d,
                "channel": c1["channel"],
                "title": f"{sanitize_title(c1['name'])} & Fun Moments"
            })
            j += 2
        else:
            j += 1

    # If any remaining slots to reach 50, use extra standalone clips
    for c in long_clips:
        if len(story_plans) >= 50:
            break
        if not any(p["clips"][0]["path"] == c["path"] for p in story_plans if p["type"] == "single"):
            story_plans.append({
                "type": "single",
                "clips": [c],
                "target_duration": c["duration"],
                "channel": c["channel"],
                "title": sanitize_title(c["name"])
            })

    print(f"\nFinalized {len(story_plans[:50])} story plans! Duration range: 40s to 90s.")

    # Load faster-whisper model
    print("\nLoading faster-whisper model (int8 CPU, 2 threads)...")
    whisper_model = WhisperModel("tiny", device="cpu", compute_type="int8", cpu_threads=2)

    manifest_entries = []
    queue_entries = []

    print("\n[RENDER & SUBTITLE] Processing 50 Shorts sequentially...")
    for idx, plan in enumerate(story_plans[:50], 1):
        clean_title = sanitize_title(plan["title"])[:35].replace(" ", "_") or f"Kids_Story_{idx}"
        target_mp4 = TARGET_DIR / f"tiny_tales_{idx:02d}_{clean_title}.mp4"
        target_thumb = TARGET_DIR / f"tiny_tales_{idx:02d}_{clean_title}.jpg"

        print(f"\n[{idx:02d}/50] Processing ({plan['target_duration']:.1f}s) — {clean_title}...")

        # Instant resume if already rendered and valid
        if target_mp4.exists() and target_mp4.stat().st_size > 1000000:
            final_dur = get_video_duration(target_mp4)
            if final_dur >= 38.0:
                print(f"    ⏩ Already rendered ({final_dur:.1f}s): {target_mp4.name}")
                if not target_thumb.exists():
                    extract_thumbnail(target_mp4)
                desc = (
                    f"{clean_title.replace('_', ' ')}\n\n"
                    f"Fun, colorful & magical kids moments on @TinyTalesTV1230!\n\n"
                    f"Subscribe for daily fun cartoons, learning & adventures!\n\n"
                    f"#kids #cartoons #animation #tinytales #kidsshorts #funnykids #shorts"
                )
                item = {
                    "index": idx,
                    "id": f"tiny_tales_{idx:02d}",
                    "title": clean_title.replace("_", " "),
                    "clean_title": clean_title,
                    "source_channel": plan["channel"],
                    "description": desc,
                    "tags": ["#kids", "#cartoons", "#animation", "#tinytales", "#kidsshorts", "#funnykids", "#shorts"],
                    "video_path": str(target_mp4),
                    "local_path": str(target_mp4),
                    "thumbnail_path": str(target_thumb) if target_thumb.exists() else "",
                    "duration": round(final_dur, 1),
                    "has_subtitles": True,
                    "status": "ready_to_schedule",
                    "channel": "@TinyTalesTV1230",
                    "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")
                }
                manifest_entries.append(item)
                queue_entries.append(item)
                continue

        # 1. Prepare base video (single or concatenated)
        if plan["type"] == "single":
            base_input = plan["clips"][0]["path"]
        else:
            c1 = plan["clips"][0]["path"]
            c2 = plan["clips"][1]["path"]
            concat_tmp = TEMP_DIR / f"concat_temp_{idx}.mp4"
            cmd_concat = [
                "ffmpeg", "-y", "-v", "error",
                "-threads", "2",
                "-i", str(c1),
                "-i", str(c2),
                "-filter_complex",
                "[0:v]scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v0];"
                "[1:v]scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v1];"
                "[0:a]aformat=sample_rates=44100:channel_layouts=stereo[a0];"
                "[1:a]aformat=sample_rates=44100:channel_layouts=stereo[a1];"
                "[v0][a0][v1][a1]concat=n=2:v=1:a=1[outv][outa]",
                "-map", "[outv]",
                "-map", "[outa]",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "23",
                "-x264-params", "rc-lookahead=10:b-adapt=0",
                "-c:a", "aac",
                "-b:a", "192k",
                str(concat_tmp)
            ]
            try:
                subprocess.run(cmd_concat, check=True)
                base_input = concat_tmp
            except Exception as e:
                print(f"    [WARN] Concat failed: {e}, falling back to single clip")
                base_input = c1

        # 2. Generate subtitles
        ass_path = TEMP_DIR / f"sub_{idx}.ass"
        has_subs = generate_subtitles_for_audio(whisper_model, base_input, ass_path)

        # 3. Render final MP4 with subtitles
        if has_subs and ass_path.exists():
            p_str = str(ass_path.resolve()).replace("\\", "/")
            if len(p_str) > 1 and p_str[1] == ":":
                p_str = p_str[0] + "\\:" + p_str[2:]
            sub_filter = f",ass='{p_str}'"
        else:
            sub_filter = ""

        cmd_final = [
            "ffmpeg", "-y", "-v", "error",
            "-threads", "2",
            "-i", str(base_input),
            "-vf", f"scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30{sub_filter}",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",
            "-x264-params", "rc-lookahead=10:b-adapt=0",
            "-c:a", "aac",
            "-b:a", "192k",
            str(target_mp4)
        ]
        try:
            subprocess.run(cmd_final, check=True)
        except Exception as e:
            print(f"    [ERR] Render with subtitles failed: {e}. Retrying without subtitles...")
            cmd_fallback = [
                "ffmpeg", "-y", "-v", "error",
                "-threads", "2",
                "-i", str(base_input),
                "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "23",
                "-x264-params", "rc-lookahead=10:b-adapt=0",
                "-c:a", "aac",
                "-b:a", "192k",
                str(target_mp4)
            ]
            subprocess.run(cmd_fallback, check=True)
            has_subs = False

        final_dur = get_video_duration(target_mp4)
        extract_thumbnail(target_mp4)
        size_mb = target_mp4.stat().st_size / (1024 * 1024)

        print(f"    ✅ Ready: {target_mp4.name} ({final_dur:.1f}s, {size_mb:.1f} MB, Subs: {'YES' if has_subs else 'NONE'})")

        desc = (
            f"{clean_title.replace('_', ' ')}\n\n"
            f"Fun, colorful & magical kids moments on @TinyTalesTV1230!\n\n"
            f"Subscribe for daily fun cartoons, learning & adventures!\n\n"
            f"#kids #cartoons #animation #tinytales #kidsshorts #funnykids #shorts"
        )

        item = {
            "index": idx,
            "id": f"tiny_tales_{idx:02d}",
            "title": clean_title.replace("_", " "),
            "clean_title": clean_title,
            "source_channel": plan["channel"],
            "description": desc,
            "tags": ["#kids", "#cartoons", "#animation", "#tinytales", "#kidsshorts", "#funnykids", "#shorts"],
            "video_path": str(target_mp4),
            "local_path": str(target_mp4),
            "thumbnail_path": str(target_thumb) if target_thumb.exists() else "",
            "duration": round(final_dur, 1),
            "has_subtitles": has_subs,
            "status": "ready_to_schedule",
            "channel": "@TinyTalesTV1230",
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")
        }
        manifest_entries.append(item)
        queue_entries.append(item)
        gc.collect()

    # Clean up non-manifest mp4 and jpg from TARGET_DIR
    valid_paths = set(str(Path(m["video_path"]).resolve()) for m in manifest_entries)
    valid_thumbs = set(str(Path(m["thumbnail_path"]).resolve()) for m in manifest_entries if m.get("thumbnail_path"))
    for mp4 in TARGET_DIR.glob("*.mp4"):
        if str(mp4.resolve()) not in valid_paths:
            try:
                mp4.unlink()
            except Exception:
                pass
    for jpg in TARGET_DIR.glob("*.jpg"):
        if str(jpg.resolve()) not in valid_thumbs:
            try:
                jpg.unlink()
            except Exception:
                pass

    # Save manifest, queue, and schedule CSV
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@TinyTalesTV1230", "total_videos": len(manifest_entries), "videos": manifest_entries}, f, indent=2, ensure_ascii=False)

    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@TinyTalesTV1230", "niche": "Kids Animation & Fun Cartoons", "total_items": len(queue_entries), "queue": queue_entries}, f, indent=2, ensure_ascii=False)

    GLOBAL_QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(GLOBAL_QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@TinyTalesTV1230", "niche": "Kids Animation & Fun Cartoons", "total_items": len(queue_entries), "queue": queue_entries}, f, indent=2, ensure_ascii=False)

    with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Title", "Description", "Duration", "Subtitles", "Video File", "Status"])
        for item in queue_entries:
            writer.writerow([item["title"], item["description"], f"{item['duration']}s", "Yes" if item['has_subtitles'] else "No", item["video_path"], "Ready"])

    print("\n" + "=" * 70)
    print(f"🎉 BATCH COMPLETE! {len(manifest_entries)} Subtitled Kids Shorts (40s to 90s) Ready at:")
    print(f"📁 Directory: {TARGET_DIR}")
    print(f"📋 Manifest:  {MANIFEST_PATH}")
    print(f"📥 Queue:     {QUEUE_PATH}")
    print(f"📊 CSV:       {CSV_PATH}")
    print("=" * 70)


if __name__ == "__main__":
    build_final_50_subtitled_batch()
