"""
Script Generator for Doodle / Stick Figure Storytelling Videos
Generates viral topics and high-retention narration scripts.
"""

import json
import re
from typing import Dict, List, Any
import requests
from .config import GROQ_API_KEY, GROQ_API_KEY_2, GEMINI_API_KEY, FORMATS

FALLBACK_TOPICS = [
    {
        "id": 1,
        "title": "Why You Procrastinate At 2 AM (And How To Stop)",
        "hook": "It's 2 AM. You promised yourself you'd sleep early, yet here you are, staring into the blue light abyss.",
        "angle": "Psychological breakdown of revenge bedtime procrastination with funny stickman relatable moments."
    },
    {
        "id": 2,
        "title": "The Brutal Truth About Being 'Busy' vs 'Productive'",
        "hook": "You worked 12 hours today, felt completely exhausted, but accomplished absolutely nothing of real value.",
        "angle": "Exposing fake work rituals and how stickman figures waste entire decades."
    },
    {
        "id": 3,
        "title": "How One Awkward Guy Accidentally Became a Millionaire",
        "hook": "Meet Bob. Bob had no special skills, hated socializing, and was terrified of public speaking.",
        "angle": "Story of an underdog stickman leveraging asymmetric internet leverage."
    },
    {
        "id": 4,
        "title": "Why Your Brain Deletes 90% Of What You Learn",
        "hook": "You just read an entire book last week, but if someone asked you right now to explain chapter three, your brain is blank.",
        "angle": "Ebbinghaus forgetting curve explained simply using expressive doodles."
    },
    {
        "id": 5,
        "title": "The Rule of 100: How Anyone Can Beat 95% Of People",
        "hook": "Most people quit whatever they start on day seventeen. Here is the unfair secret to winning.",
        "angle": "Consistency math made dead simple with stickman visuals."
    }
]


def _call_groq(prompt: str, system_msg: str) -> str:
    """Helper to query Groq LLM API with fallback models and keys."""
    keys = [k for k in [GROQ_API_KEY, GROQ_API_KEY_2] if k]
    models = ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]

    for key in keys:
        for model in models:
            try:
                resp = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system_msg},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 1500
                    },
                    timeout=20
                )
                if resp.status_code == 200:
                    return resp.json()["choices"][0]["message"]["content"]
            except Exception:
                continue
    return ""


def generate_topic_ideas(count: int = 5) -> List[Dict[str, Any]]:
    """Generates viral topic ideas designed for stick figure / doodle videos."""
    system_msg = "You are a master YouTube viral strategist specializing in doodle and stickman storytelling channels. Respond strictly with JSON."
    prompt = f"""
Generate {count} viral video topic ideas suitable for minimalist stickman doodle animations.
Each idea must have:
- "id": integer 1 to {count}
- "title": High-CTR clickable title
- "hook": 1-sentence pattern interrupt
- "angle": 1-sentence explanation of why it hooks viewers

Return valid JSON:
[
  {{"id": 1, "title": "...", "hook": "...", "angle": "..."}}
]
"""
    raw = _call_groq(prompt, system_msg)
    if raw:
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                pass
    return FALLBACK_TOPICS[:count]


def generate_script(topic: str, video_format: str = "shorts") -> Dict[str, Any]:
    """
    Generates a full stick figure storytelling script.
    Optimized for voiceover pacing with natural pause points.
    """
    fmt = FORMATS.get(video_format, FORMATS["shorts"])
    target_words = fmt["target_words"]
    min_w, max_w = target_words

    system_msg = (
        "You are an elite scriptwriter for viral stick figure / doodle storytelling videos. "
        "Your stories are humorous, relatable, fast-paced, and punchy. Every sentence creates a clear mental picture for a stickman illustration. Respond strictly with JSON."
    )

    prompt = f"""
Write a viral stick-figure storytelling script for YouTube ({video_format}).
Topic: "{topic}"

CRITICAL SCRIPT RULES:
1. Target length: {min_w} to {max_w} spoken words.
2. Structure:
   - Hook: Shocking or ultra-relatable opening line that makes the viewer immediately pay attention.
   - Pacing: Short, crisp sentences. NO run-on sentences. Every sentence must have a natural pause.
   - Style: Conversational, witty, vivid, featuring a relatable stickman character ("Bob", "You", etc.).
3. Return raw JSON ONLY in this format:
{{
  "title": "Viral Clickable Title",
  "hook": "Opening sentence",
  "full_script": "The complete spoken script without timestamps or brackets.",
  "scenes": [
    {{
      "sentence": "The exact spoken sentence.",
      "visual_action": "What the stick figure is doing in this scene (e.g. stickman staring at phone in bed in dark room)"
    }}
  ],
  "tags": ["#shorts", "#doodle", "#storytelling"]
}}
"""
    raw = _call_groq(prompt, system_msg)
    if raw:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
                if "scenes" in data and len(data["scenes"]) >= 4:
                    return data
            except Exception:
                pass

    # Built-in robust fallback script if LLM is unavailable
    return {
        "title": "Why You Can't Sleep At 2 AM 😴",
        "hook": "It's 2 AM at night. You promised yourself you'd sleep early.",
        "full_script": (
            "It's 2 AM at night. You promised yourself you'd sleep early. "
            "Yet here you are, scrolling social media, looking for nothing. "
            "Scientists call this revenge bedtime procrastination. "
            "When your day feels controlled by work, meetings, or school, your brain rebels at night. "
            "Nighttime is the only time nobody asks you for anything. "
            "So you sacrifice tomorrow's energy just to feel free for two hours. "
            "To break this loop, don't just put your phone away. "
            "Schedule thirty minutes of pure guilt-free playtime before 9 PM. "
            "Give your brain its freedom early, and you'll finally sleep like a baby."
        ),
        "scenes": [
            {"sentence": "It's 2 AM at night.", "visual_action": "Stick figure lying in bed looking at glowing digital clock saying 2:00 AM"},
            {"sentence": "You promised yourself you'd sleep early.", "visual_action": "Stick figure remembering his determined self earlier in the day"},
            {"sentence": "Yet here you are, scrolling social media, looking for nothing.", "visual_action": "Stick figure in dark room holding glowing phone scrolling with thumb blank face"},
            {"sentence": "Scientists call this revenge bedtime procrastination.", "visual_action": "Stickman doctor wearing lab coat pointing at chalkboard chart with big words"},
            {"sentence": "When your day feels controlled by work, meetings, or school, your brain rebels at night.", "visual_action": "Stickman overwhelmed under huge pile of paperwork and boss yelling"},
            {"sentence": "Nighttime is the only time nobody asks you for anything.", "visual_action": "Stickman relaxing peacefully under moonlight with silence around him"},
            {"sentence": "So you sacrifice tomorrow's energy just to feel free for two hours.", "visual_action": "Stickman smiling at phone while his future self in the corner is exhausted and crying"},
            {"sentence": "To break this loop, don't just put your phone away.", "visual_action": "Stickman throwing phone out the window but looking unsatisfied"},
            {"sentence": "Schedule thirty minutes of pure guilt-free playtime before 9 PM.", "visual_action": "Stickman happily playing video games or reading book at 8 PM with clock ticking"},
            {"sentence": "Give your brain its freedom early, and you'll finally sleep like a baby.", "visual_action": "Stick figure sleeping peacefully in bed with a smile, night sky outside"}
        ],
        "tags": ["#shorts", "#doodle", "#psychology", "#sleep", "#lifehacks"]
    }
