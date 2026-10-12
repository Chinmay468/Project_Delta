"""
Doodle Prompt Builder
Generates consistent, high-contrast stick-figure doodle prompts for each scene.
Outputs JSON and copyable TXT prompt files matching the tutorial workflow.
"""

from pathlib import Path
from typing import Dict, List, Any
import json
from .config import DOODLE_STYLE_PREFIX, DOODLE_STYLE_SUFFIX


def build_scene_prompts(scenes: List[Dict[str, Any]], output_dir: Path) -> List[Dict[str, Any]]:
    """
    Transforms aligned scenes into consistent stick-figure prompts.
    Saves prompts.json and prompts.txt manifest.
    """
    prompt_records = []
    txt_lines = []

    for item in scenes:
        idx = item["scene_index"]
        action = item.get("visual_action") or item.get("text", "")
        start_t = item.get("start_time", 0.0)
        end_t = item.get("end_time", 0.0)

        # Build full prompt
        full_prompt = f"{DOODLE_STYLE_PREFIX}{action}{DOODLE_STYLE_SUFFIX}"

        record = {
            "scene_index": idx,
            "start_time": start_t,
            "end_time": end_t,
            "duration": item.get("duration", 0.0),
            "text": item.get("text", ""),
            "action": action,
            "prompt": full_prompt
        }
        prompt_records.append(record)

        # Format line for TXT file (Scene # | Timestamp | Prompt)
        txt_lines.append(f"Scene {idx:02d} [{start_t:.2f}s - {end_t:.2f}s]: {full_prompt}")

    # Save to disk
    json_path = output_dir / "prompts.json"
    txt_path = output_dir / "prompts.txt"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(prompt_records, f, indent=2, ensure_ascii=False)

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(txt_lines))

    print(f"[PROMPTS] Saved {len(prompt_records)} doodle prompts to:")
    print(f"  -> {json_path}")
    print(f"  -> {txt_path}")

    return prompt_records
