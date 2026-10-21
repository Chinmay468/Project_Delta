import sys
import json
from pathlib import Path
from faster_whisper import WhisperModel

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
REELS_DIR = Path(r"D:\Media\shorts\diepvo8265_reels")
OUT_FILE = ROOT / "scratch" / "episodes_08_13_transcripts.json"
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

model = WhisperModel("base", device="cpu", compute_type="int8")

episodes = [
    (8, "Penny uses Beverly to get back at Leonard"),
    (9, "Bernadette forms a secret girls club"),
    (10, "Leonard is away on a business trip, and Sheldon shares"),
    (11, "Sheldon and Amys first kiss"),
    (12, "Sheldons sweater punishment for Leonard"),
    (13, "Clueless Stuart"),
]

all_transcripts = {}

for ep_num, title_hint in episodes:
    print(f"\n{'='*60}\nTranscribing Episode {ep_num:02d}: {title_hint}\n{'='*60}")
    ep_data = {}
    for part in [1, 2]:
        pattern = f"diepvo8265_{ep_num:02d}_part{part}_*.mp4"
        matches = list(REELS_DIR.glob(pattern))
        if not matches:
            print(f"Warning: No match for {pattern}")
            continue
        video_path = matches[0]
        print(f"  Part {part}: {video_path.name}")
        segments, info = model.transcribe(str(video_path), beam_size=5)
        seg_list = []
        for seg in segments:
            seg_list.append({
                "start": round(seg.start, 2),
                "end": round(seg.end, 2),
                "text": seg.text.strip()
            })
        ep_data[f"part{part}"] = {
            "file": str(video_path),
            "filename": video_path.name,
            "duration": round(info.duration, 2),
            "segments": seg_list
        }
    all_transcripts[f"ep_{ep_num:02d}"] = ep_data

with open(OUT_FILE, "w", encoding="utf-8") as f:
    json.dump(all_transcripts, f, indent=2, ensure_ascii=False)

print(f"\nAll transcripts saved to: {OUT_FILE}")
