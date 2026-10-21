import sys
import json
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
MEGA_URL = "https://mega.nz/folder/21wRAJrB#f_uFSkjXcFbbOlBG2t3eog"

# 1. Update daily_reel.yml
workflow_file = ROOT / ".github" / "workflows" / "daily_reel.yml"
lines = workflow_file.read_text(encoding="utf-8").splitlines(keepends=True)
new_lines = []
inserted = False
for line in lines:
    new_lines.append(line)
    if "34okAaJA#14KYGPHIO7fNnWR75MezeQ" in line and not inserted:
        indent = line[:line.find("mega-get")]
        new_lines.append(f'{indent}mega-get "{MEGA_URL}" ./media_downloads/ || true\n')
        inserted = True

if inserted:
    workflow_file.write_text("".join(new_lines), encoding="utf-8")
    print(f"Updated {workflow_file.name} with new MEGA folder.")
else:
    print(f"Warning: Could not insert into {workflow_file.name}")

# 2. Update instagram_queue.json
ig_file = ROOT / "data" / "instagram_queue.json"
with open(ig_file, "r", encoding="utf-8") as f:
    ig_data = json.load(f)

ig_updated_count = 0
for it in ig_data.get("queue", []):
    fn = it.get("file_name", "")
    if fn.startswith("batch4_") or fn.startswith("batch5_") or fn.startswith("batch6_") or \
       fn.startswith("batch7_") or fn.startswith("batch8_") or fn.startswith("batch9_"):
        it["mega_folder"] = MEGA_URL
        ig_updated_count += 1

with open(ig_file, "w", encoding="utf-8") as f:
    json.dump(ig_data, f, indent=2, ensure_ascii=False)
print(f"Updated {ig_updated_count} items in {ig_file.name} with mega_folder.")

# 3. Update facebook_queue.json
fb_file = ROOT / "data" / "facebook_queue.json"
with open(fb_file, "r", encoding="utf-8") as f:
    fb_data = json.load(f)

fb_updated_count = 0
for it in fb_data.get("queue", []):
    fn = it.get("file_name", "")
    if fn.startswith("batch4_") or fn.startswith("batch5_") or fn.startswith("batch6_") or \
       fn.startswith("batch7_") or fn.startswith("batch8_") or fn.startswith("batch9_"):
        it["mega_folder"] = MEGA_URL
        fb_updated_count += 1

with open(fb_file, "w", encoding="utf-8") as f:
    json.dump(fb_data, f, indent=2, ensure_ascii=False)
print(f"Updated {fb_updated_count} items in {fb_file.name} with mega_folder.")
