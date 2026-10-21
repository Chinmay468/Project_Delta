import sys
import json
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
transcript_file = ROOT / "scratch" / "episodes_08_13_transcripts.json"

with open(transcript_file, "r", encoding="utf-8") as f:
    data = json.load(f)

for ep_key, parts in data.items():
    print(f"\n{'='*70}\nEPISODE: {ep_key}\n{'='*70}")
    for p_key, p_info in parts.items():
        print(f"\n--- {p_key} ({p_info['filename']}, dur={p_info['duration']}s) ---")
        for s in p_info["segments"]:
            print(f"[{s['start']:5.1f}s -> {s['end']:5.1f}s] {s['text']}")
