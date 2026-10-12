"""
Viral Script Generator for Faceless Shorts
=========================================
Generates fast-paced, high-retention 45-55 second scripts.
Format:
- 3-Second Psychological Hook (forces viewer to stop scrolling)
- Fast-paced body (short punchy sentences, ~140-160 words total)
- Timed visual B-roll search queries per sentence
- High-CTR Title, Description, and Viral Hashtags
"""

import json
import random
import re
from typing import Dict, List, Any
import requests
from .config import GEMINI_API_KEY, GROQ_API_KEY, GROQ_API_KEY_2, IS_KIDS

KIDS_FALLBACK_STORIES = [
    {
        "title": "The Little Bunny Who Shared 🐰",
        "hook": "Barnaby was a little bunny with three giant, juicy carrots, but he was all alone.",
        "moral": "Sharing with others brings true happiness.",
        "scenes": [
            {"text": "Barnaby was a little bunny with three giant, juicy carrots.", "visual": "cute cartoon bunny carrot"},
            {"text": "He thought eating them all by himself would make him the happiest rabbit in the meadow.", "visual": "cartoon sunny green meadow"},
            {"text": "Then, he saw a tiny little mouse who had not eaten all day.", "visual": "cute cartoon mouse forest"},
            {"text": "Barnaby hesitated, but then smiled and shared his biggest carrot.", "visual": "cartoon animals sharing food"},
            {"text": "The little mouse's eyes sparkled with joy, and they played together until sunset.", "visual": "cartoon animals playing meadow sunset"},
            {"text": "Barnaby realized that food fills your tummy, but sharing fills your heart.", "visual": "cartoon happy rabbit smiling rainbow"},
            {"text": "Remember, kindness always creates friends. Subscribe for more Tiny Tales!", "visual": "cartoon colorful magical meadow"}
        ],
        "tags": ["#kidsstories", "#moralstories", "#tinytales", "#kidsanimation", "#bedtimestories", "#shorts"]
    },
    {
        "title": "The Slow Turtle Who Never Gave Up 🐢",
        "hook": "Toby the turtle was the slowest animal in the whole green forest.",
        "moral": "Never give up, because steady steps always finish the race.",
        "scenes": [
            {"text": "Toby the turtle was the slowest animal in the whole green forest.", "visual": "cute cartoon turtle forest"},
            {"text": "All the squirrels and rabbits zoomed past him every morning.", "visual": "cartoon squirrel running fast forest"},
            {"text": "One day, a huge hill stood in front of Toby's favorite pond.", "visual": "cartoon green hill nature sunny"},
            {"text": "The other animals gave up and sat down tired.", "visual": "cartoon tired rabbit sitting tree"},
            {"text": "Step by tiny step, Toby kept walking without stopping.", "visual": "cartoon cute turtle walking determined"},
            {"text": "By afternoon, Toby was splashing happily at the top of the hill!", "visual": "cartoon pond water splash happy"},
            {"text": "It doesn't matter how slow you go, as long as you do not stop. Subscribe to Tiny Tales!", "visual": "cartoon celebrating forest animals"}
        ],
        "tags": ["#kidsstories", "#moralstories", "#perseverance", "#tinytales", "#childrenstories", "#shorts"]
    }
]

VIRAL_WEALTH_TOPICS = [
    {
        "title": "The 1% Rule of Money Nobody Teaches in School",
        "hook": "Ninety-nine percent of people spend their entire lives trading time for money. But the ultra-wealthy play a completely different game.",
        "scenes": [
            {"text": "Ninety-nine percent of people spend their entire lives trading time for money.", "visual": "crowd walking in city rush hour"},
            {"text": "But the ultra-wealthy play a completely different game.", "visual": "luxury skyscraper view penthouse"},
            {"text": "They don't work for dollars. They buy assets that work for them while they sleep.", "visual": "stock market digital screen"},
            {"text": "When you earn a salary, you are taxed before the money ever touches your bank account.", "visual": "counting stack of cash money"},
            {"text": "The rich use corporate debt and depreciation to legally pay zero in income tax.", "visual": "signing business contract luxury pen"},
            {"text": "Then, they borrow against their appreciating assets to fund their lifestyle completely tax-free.", "visual": "luxury sports car driving"},
            {"text": "Stop saving cash that depreciates every single year.", "visual": "burning paper inflation visual"},
            {"text": "Start buying equity, real estate, and digital assets.", "visual": "modern architecture mansion real estate"},
            {"text": "The game was never meant to be fair. It was meant to be understood. Follow for more.", "visual": "golden vault door opening"}
        ],
        "tags": ["#money #wealth #rich #financialfreedom #millionairemindset #investing #shorts"]
    },
    {
        "title": "Why You Will Stay Broke If You Keep Saving Money",
        "hook": "Banks are laughing at you right now. While they pay you half a percent on your savings, they're using your money to make billions.",
        "scenes": [
            {"text": "Banks are laughing at you right now.", "visual": "grand financial bank building"},
            {"text": "While they pay you half a percent on your savings, they use your money to make billions.", "visual": "counting cash money vault"},
            {"text": "With inflation hovering at record highs, money sitting in a savings account loses purchasing power every day.", "visual": "falling stock chart red"},
            {"text": "In ten years, your ten thousand dollars will buy half of what it buys today.", "visual": "clock ticking fast motion"},
            {"text": "The wealthy never store wealth in fiat currency.", "visual": "gold bars shiny vault"},
            {"text": "They convert depreciating cash into cash-flowing assets as fast as possible.", "visual": "modern luxury high rise building"},
            {"text": "Rental properties, dividend stocks, and profitable businesses.", "visual": "entrepreneur working laptop luxury"},
            {"text": "Cash is trash unless it's moving.", "visual": "dollar bills flying"},
            {"text": "Put your money to work, or work until you die. Save this video.", "visual": "success man suit luxury view"}
        ],
        "tags": ["#finance #moneytips #investing #wealthbuilding #entrepreneur #shorts #viral"]
    },
    {
        "title": "The Psychological Trick Behind Apple's Trillion-Dollar Pricing",
        "hook": "Ever wonder why Apple products are priced so specifically? It's not an accident. It's a calculated psychological trap.",
        "scenes": [
            {"text": "Ever wonder why Apple products are priced so specifically?", "visual": "apple store modern interior"},
            {"text": "It's not an accident. It's a calculated psychological trap.", "visual": "iphone glowing dark background"},
            {"text": "Notice how the base storage model is always slightly too small for everyday use?", "visual": "smartphone screen storage full"},
            {"text": "That's called the Decoy Effect.", "visual": "chess game strategy thinking"},
            {"text": "By pricing the upgrade just one hundred dollars higher, your brain doesn't see a luxury cost.", "visual": "credit card payment terminal"},
            {"text": "It sees a bargain.", "visual": "shopping bags luxury retail"},
            {"text": "You walked in planning to spend eight hundred dollars, and walked out spending twelve hundred.", "visual": "cash register receipt printed"},
            {"text": "The greatest businesses don't sell products.", "visual": "futuristic tech display glowing"},
            {"text": "They sell status and psychological dopamine. Follow to see through the matrix.", "visual": "luxury lifestyle watch wrist"}
        ],
        "tags": ["#business #psychology #apple #marketingstrategy #moneyhacks #shorts #richmindset"]
    },
    {
        "title": "How Rockefeller Controlled 90% of the World's Oil",
        "hook": "John D. Rockefeller didn't become the richest man in history by finding oil. He became rich by destroying everyone who did.",
        "scenes": [
            {"text": "John D. Rockefeller didn't become the richest man in history by finding oil.", "visual": "vintage vintage oil pump field"},
            {"text": "He became rich by destroying everyone who did.", "visual": "old black and white industrial era"},
            {"text": "While wildcatters risked their lives drilling empty holes in the dirt,", "visual": "muddy oil refinery fire"},
            {"text": "Rockefeller secretly bought up every single refinery and railroad tank car in the country.", "visual": "old steam train tracks freight"},
            {"text": "He offered competitors a choice: Sell out to Standard Oil, or be crushed by predatory shipping discounts.", "visual": "dramatic business handshake retro"},
            {"text": "Within fifteen years, he controlled ninety percent of all oil refining in the United States.", "visual": "oil tanker ship ocean sunset"},
            {"text": "His wealth reached nearly four hundred billion dollars in today's money.", "visual": "stacks of gold vintage vault"},
            {"text": "The lesson? Don't dig for gold. Own the shovels.", "visual": "modern billionaire private jet"},
            {"text": "Follow for more ruthless wealth secrets from history.", "visual": "vintage portrait dramatic lighting"}
        ],
        "tags": ["#history #rockefeller #wealth #monopoly #billionaire #moneysecrets #shorts"]
    }
]


KIDS_PROMPT = """
Write an original moral story for a 35-45 second YouTube Short for children aged 3-8, on this theme: "{topic}".
Channel: Tiny Tales TV.

Rules:
1. Start with a warm, curious opening line that makes a child want to keep watching (8-14 words).
2. Total length: 90 to 120 words. Very simple words and short sentences a 5-year-old understands.
3. A clear little story: a cute character, a small problem, a kind or clever choice, a happy ending.
4. The last scene states the moral in one short sentence, then: "Subscribe for more Tiny Tales!"
5. Absolutely nothing scary, violent, sad-heavy, or unsafe to copy. No brand or real-person names.
6. Divide into 6 to 8 scenes. Each scene has:
   - "text": the spoken sentence(s).
   - "visual": a 2-4 word search for a CARTOON ANIMATION clip, e.g. "cartoon rabbit forest", "cartoon sunny meadow".
7. Return JSON ONLY:
{{
  "title": "Short catchy title with an emoji, e.g. The Kind Little Rabbit 🐰",
  "hook": "opening line",
  "moral": "the moral in one sentence",
  "scenes": [{{"text": "...", "visual": "..."}}],
  "tags": ["#kidsstories", "#moralstories", "..."]
}}
"""

KIDS_STORY_THEMES = [
    "a turtle who learns patience", "a bunny who shares his carrots", "an elephant who helps a tiny ant",
    "a lion cub who learns to say sorry", "a little bird who keeps trying to fly", "a puppy who tells the truth",
    "a squirrel who saves food for winter", "a kitten who makes a new friend", "a duckling who is different and special",
    "a monkey who learns to listen", "a bear who is kind to a lost butterfly", "a little star who helps the moon",
    "a fox who learns honesty is best", "a crow who thinks cleverly", "two friends who learn teamwork",
    "a mouse who is brave in a kind way", "a giraffe who helps others reach", "a frog who learns to be grateful",
]


def generate_script_with_ai(topic: str) -> Dict[str, Any]:
    """Generates a high-retention script using Groq or Gemini API if keys are present."""
    if IS_KIDS:
        prompt = KIDS_PROMPT.format(topic=topic)
        system_msg = "You are a gentle, award-winning children's storyteller writing safe, original short stories. Respond strictly with raw JSON."
    else:
        system_msg = "You are an elite short-form video scriptwriter. You specialize in viral psychology, money secrets, and pattern interrupts. Respond strictly with raw JSON."
        prompt = f"""
Create a viral 45-second YouTube Short / Instagram Reel script on this topic: "{topic}".
Niche: High-CPM Wealth, Psychology, or Untold Business History.

Rules:
1. Hook (First sentence): Must be 8-15 words. Shocking, curiosity-inducing, psychological pattern interrupt.
2. Total script length: Between 120 and 150 words (around 45-50 seconds when spoken).
3. Fast pacing: Divide the script into 8 to 10 punchy scenes.
4. Each scene must have:
   - "text": The spoken sentence.
   - "visual": A 2-4 word stock video search keyword (e.g. "luxury vault", "stock market chart", "money burning").
5. Return JSON ONLY with this structure:
{{
  "title": "Clickbait yet accurate viral title",
  "hook": "First hook sentence",
  "scenes": [
    {{"text": "...", "visual": "..."}}
  ],
  "tags": ["#wealth", "#money", "..."]
}}
"""
    # 1. Try Groq (Ultra-fast LLM inference)
    groq_keys = [k for k in [GROQ_API_KEY, GROQ_API_KEY_2] if k]
    groq_models = ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]

    for key in groq_keys:
        for model in groq_models:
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
                        "max_tokens": 1200
                    },
                    timeout=15
                )
                if resp.status_code == 200:
                    raw_content = resp.json()["choices"][0]["message"]["content"]
                    match = re.search(r"\{.*\}", raw_content, re.DOTALL)
                    if match:
                        parsed = json.loads(match.group(0))
                        if "scenes" in parsed and len(parsed["scenes"]) >= 4:
                            print(f"[SCRIPT AI] Successfully generated viral script via Groq ({model})")
                            return parsed
                elif resp.status_code == 429:
                    print(f"[SCRIPT AI] Groq rate limited on {model}, trying next key/model...")
                    break
            except Exception as e:
                print(f"[SCRIPT AI] Groq attempt failed ({model}): {e}")

    # 2. Try Gemini
    if GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
            resp = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                json={"contents": [{"parts": [{"text": prompt + "\nRespond with valid JSON only."}]}]},
                timeout=15
            )
            if resp.status_code == 200:
                text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                clean_json = re.search(r"\{.*\}", text, re.DOTALL)
                if clean_json:
                    return json.loads(clean_json.group(0))
        except Exception as e:
            print(f"[SCRIPT AI] Gemini error: {e}")

    return None


def get_or_generate_script(topic: str = None) -> Dict[str, Any]:
    """Returns a script from AI or selects from the curated vault (profile-aware)."""
    if IS_KIDS:
        if not topic:
            topic = random.choice(KIDS_STORY_THEMES)
        ai_script = generate_script_with_ai(topic)
        if ai_script:
            return ai_script
        return random.choice(KIDS_FALLBACK_STORIES)

    if topic:
        ai_script = generate_script_with_ai(topic)
        if ai_script:
            return ai_script
        # If no AI keys, format the custom topic
        return {
            "title": topic,
            "hook": f"Most people don't know the real truth about {topic}.",
            "scenes": [
                {"text": f"Most people don't know the real truth about {topic}.", "visual": "dramatic luxury architecture"},
                {"text": "When you examine how the top one percent think, everything changes.", "visual": "chess game strategy move"},
                {"text": "The modern system was built to keep you trading hours for pennies.", "visual": "clock ticking rush hour"},
                {"text": "Wealth is created through leverage, ownership, and asymmetric bets.", "visual": "stock market digital graph"},
                {"text": "Those who understand the rules collect the profits.", "visual": "counting stack of cash"},
                {"text": "Those who don't spend their entire lives paying the price.", "visual": "lone man walking city rain"},
                {"text": "Shift your mindset from consumer to owner today.", "visual": "golden vault opening"},
                {"text": "Follow for daily wealth and psychology insights.", "visual": "modern penthouse sunset"}
            ],
            "tags": ["#wealth #money #psychology #millionaire #investing #shorts"]
        }

    # Pick a random curated high-performing script
    return random.choice(VIRAL_WEALTH_TOPICS)
