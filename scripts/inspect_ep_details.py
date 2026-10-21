import sys
import json
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
with open(ROOT / "scratch" / "episodes_08_13_transcripts.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for ep_num in [9, 10, 11, 12]:
    key = f"ep_{ep_num:02d}"
    print(f"\n{'='*70}\n{key}\n{'='*70}")
    for p in ["part1", "part2"]:
        p_data = data[key][p]
        print(f"\n--- {p} ({p_data['filename']}) ---")
        for s in p_data["segments"]:
            print(f"[{s['start']:5.1f} -> {s['end']:5.1f}] {s['text']}")
