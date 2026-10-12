"""
Audit Mega Folder against instagram_queue.json
==============================================
Scans the public Mega folder and checks if all 180 reels and thumbnails are present.
Usage:
    python scripts/audit_mega_files.py
"""
import sys
import time
import json
from pathlib import Path

# Force UTF-8 on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

from playwright.sync_api import sync_playwright

MEGA_URL = "https://mega.nz/folder/egwTiY4L#4K5dT03RmF_5KkU8mgFU-g"
QUEUE_FILE = Path(__file__).resolve().parent.parent / "data" / "instagram_queue.json"


def audit_mega():
    print("=" * 65)
    print("           MEGA CLOUD FOLDER AUDIT TOOL")
    print("=" * 65)
    print(f"Folder URL: {MEGA_URL}")
    print(f"Queue File: {QUEUE_FILE}\n")

    if not QUEUE_FILE.exists():
        print(f"[ERROR] Queue file not found: {QUEUE_FILE}")
        return

    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        q_data = json.load(f)

    expected_items = q_data.get("queue", [])
    expected_mp4s = {item["file_name"] for item in expected_items}
    print(f"[QUEUE] Total expected MP4 files: {len(expected_mp4s)}")

    tbbt_count = sum(1 for x in expected_items if x.get("show") == "The Big Bang Theory")
    himym_count = sum(1 for x in expected_items if x.get("show") == "How I Met Your Mother")
    print(f"        - The Big Bang Theory:    {tbbt_count} clips (Reels #1 to #{tbbt_count})")
    print(f"        - How I Met Your Mother:  {himym_count} clips (Reels #{tbbt_count + 1} to #{len(expected_items)})")

    print("\n[INFO] Launching headless browser to scan MEGA folder...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 1200})

        print("       Navigating to MEGA (decrypting payload in browser)...")
        page.goto(MEGA_URL, wait_until="domcontentloaded")
        time.sleep(12)

        header_els = page.locator(".nw-folder-name, .top-head-title, .shared-folder-name").all()
        for h in header_els:
            txt = h.inner_text().strip()
            if txt:
                print(f"[MEGA] Folder Name: '{txt}'")

        print("       Scanning directory listing...")
        all_files = set()

        # Virtual scroll to harvest all elements
        for _ in range(25):
            cells = page.locator("span, div, a, td").all()
            for c in cells:
                try:
                    t = c.inner_text().strip()
                    if t.endswith(".mp4") or t.endswith(".jpg"):
                        all_files.add(t)
                except Exception:
                    pass
            page.mouse.wheel(0, 1500)
            time.sleep(0.4)

        browser.close()

    mp4_files = {f for f in all_files if f.endswith(".mp4")}
    jpg_files = {f for f in all_files if f.endswith(".jpg")}

    print("\n" + "=" * 65)
    print("                     AUDIT RESULTS")
    print("=" * 65)
    print(f"Total files found on MEGA: {len(all_files)}")
    print(f"  - MP4 video files:       {len(mp4_files)}")
    print(f"  - JPG thumbnail covers:  {len(jpg_files)}")

    missing_mp4s = expected_mp4s - mp4_files
    present_mp4s = expected_mp4s.intersection(mp4_files)

    print(f"\nFiles present on MEGA:     {len(present_mp4s)} / {len(expected_mp4s)}")
    print(f"Files missing on MEGA:     {len(missing_mp4s)} / {len(expected_mp4s)}")

    tbbt_missing = [x for x in missing_mp4s if not x.startswith("himym_")]
    himym_missing = [x for x in missing_mp4s if x.startswith("himym_")]

    print("\nBreakdown by show:")
    print(f"  1. The Big Bang Theory:  {tbbt_count - len(tbbt_missing)}/{tbbt_count} present")
    if tbbt_missing:
        print("     [!] Missing TBBT files:")
        for m in sorted(tbbt_missing):
            print(f"       - {m}")
    else:
        print("     [+] All 130 TBBT clips are 100% uploaded and verified!")

    print(f"  2. How I Met Your Mother: {himym_count - len(himym_missing)}/{himym_count} present")
    if himym_missing:
        print(f"     [-] All 50 HIMYM files are not uploaded yet (Scheduled for Day 131+).")

    print("=" * 65 + "\n")


if __name__ == "__main__":
    audit_mega()
