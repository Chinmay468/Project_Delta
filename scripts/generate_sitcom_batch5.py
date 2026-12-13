"""
Sitcom Vault Batch 5 Generator (Episodes 26-40, 30 Reels)
=========================================================
1. Takes pre-split reels for Episodes 26-40 from D:\\Media\\shorts\\diepvo8265_reels
2. Composites a clean top Frame-0 hook banner + bottom @SitcomVaultDaily handle badge
   in the letterbox blur zones and pre-encodes to Meta/YouTube-optimal H.264 (<11 MB)
   into D:\\Media\\shorts\\sitcom_batch5
3. Appends all 30 items ONLY to data/instagram_queue.json (shared by Instagram
   @sitcomvaultdaily and YouTube @sitcomvaultdaily; Facebook queue untouched).
"""

import sys
import io
import json
import textwrap
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image, ImageDraw, ImageFont

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

ROOT = Path(__file__).resolve().parent.parent
SRC_REELS_DIR = Path(r"D:\Media\shorts\diepvo8265_reels")
OUT_REELS_DIR = Path(r"D:\Media\shorts\sitcom_batch5")
OVERLAY_DIR = OUT_REELS_DIR / "_overlays"
IG_QUEUE_FILE = ROOT / "data" / "instagram_queue.json"
FONT_PATH = r"C:\Windows\Fonts\arialbd.ttf"

EPISODES_METADATA = [
    {
        "ep": 26,
        "hook_p1": "Sheldon Tests An Emotion Machine",
        "hook_p2": "Sheldon Doesn't Need Empathy?",
        "title_p1": "[Part 1/2] Sheldon Tests An Emotion Reading Machine 🤣",
        "title_p2": "[Part 2/2] Sheldon Confirms He Needs Zero Help 💀",
        "yt_p1": "Sheldon Tests An Emotion Machine On His Friends 🤣",
        "yt_p2": "Why Sheldon Thinks He Doesn't Need An Emotion Machine 💀",
        "caption_p1": "MIT invents a machine that reads human emotions and Sheldon immediately thinks he's smarter than it 🤣\n\nWould you pass Sheldon's emotional IQ test? Drop a comment 👇\n\n#TheBigBangTheory #SheldonCooper #TBBT #SitcomVault #FunnyMoments",
        "caption_p2": "Sheldon trying to prove he already reads sarcasm while missing every obvious cue 💀\n\nTag someone who acts just like Sheldon! 👇\n\n#TheBigBangTheory #JimParsons #LeonardHofstadter #SitcomReels #Comedy",
        "comment_p1": "Howard testing it on Sheldon was pure setup comedy 😂",
        "comment_p2": "Sheldon claiming he reads sarcasm effortlessly is ironic gold 💀",
    },
    {
        "ep": 27,
        "hook_p1": "Sheldon Loses His Childlike Wonder",
        "hook_p2": "Howard & Sheldon Go Full Kid Mode",
        "title_p1": "[Part 1/2] Sheldon Tries To Keep His Childlike Wonder 😂",
        "title_p2": "[Part 2/2] Sheldon's Bizarre Cure For Growing Up 💀",
        "yt_p1": "Sheldon Panics Over Losing His Childlike Wonder 😂",
        "yt_p2": "How Sheldon Tries To Unlock His Inner Child 💀",
        "caption_p1": "Sheldon realizes he's getting older and recruits the gang to help him recover his childlike wonder 😂\n\nWhat brings out your inner kid? Tell us below 👇\n\n#TheBigBangTheory #SheldonCooper #HowardWolowitz #SitcomVault #ComedyClips",
        "caption_p2": "Watch Sheldon test every absurd scientific theory to feel 8 years old again 💀\n\nFollow @sitcomvaultdaily for daily Big Bang Theory clips! 👇\n\n#TheBigBangTheory #JimParsons #SitcomReels #FunnyTV #TBBT",
        "comment_p1": "Only Sheldon treats having fun like a physics lab experiment 😂",
        "comment_p2": "Howard being the test subject makes this twice as funny 💀",
    },
    {
        "ep": 28,
        "hook_p1": "Sheldon & Amy Build A Carpet Fort",
        "hook_p2": "Inside Sheldon & Amy's Giant Fort",
        "title_p1": "[Part 1/2] Sheldon & Amy Build A Blanket Fort 😍",
        "title_p2": "[Part 2/2] Sheldon's Strict Rules Inside The Fort 🤣",
        "yt_p1": "Sheldon And Amy Built A Living Room Carpet Fort 😍",
        "yt_p2": "Sheldon Invites Amy To Stay Inside Their Blanket Fort 🤣",
        "caption_p1": "Date night for Sheldon and Amy means engineering a giant blanket fort in the apartment 😍\n\nAre Shamy the cutest couple on TV? Vote below 👇\n\n#TheBigBangTheory #Shamy #SheldonAndAmy #SitcomVault #Wholesome",
        "caption_p2": "Even inside a cozy blanket fort, Sheldon still manages to turn it into a big milestone 🤣❤️\n\nDrop a ❤️ for Sheldon & Amy! 👇\n\n#TheBigBangTheory #JimParsons #MayimBialik #SitcomReels #FunnyMoments",
        "comment_p1": "This is peak relationship goals honestly 😍",
        "comment_p2": "Leonard & Penny's reaction walking in is priceless 🤣",
    },
    {
        "ep": 29,
        "hook_p1": "Raj Moves Into Sheldon's Old Room",
        "hook_p2": "Beverly Psychoanalyzes Sheldon 💀",
        "title_p1": "[Part 1/2] Sheldon Panics When Raj Takes His Room 😂",
        "title_p2": "[Part 2/2] Beverly Exposes Sheldon In Seconds 💀",
        "yt_p1": "Sheldon Can't Stand Raj Moving Into His Old Room 😂",
        "yt_p2": "Beverly Hofstadter Nails Why Sheldon Is Still Jealous 💀",
        "caption_p1": "Sheldon moved out weeks ago, yet still loses his mind when Raj moves into his old bedroom 😂\n\nWho would you want as a roommate: Sheldon or Raj? 👇\n\n#TheBigBangTheory #SheldonCooper #RajKoothrappali #SitcomVault #TBBT",
        "caption_p2": "Beverly Hofstadter arrives and reads Sheldon's entire psychology in one brutal sentence 💀\n\nNobody escapes Beverly's diagnosis 😂 Thoughts? 👇\n\n#TheBigBangTheory #BeverlyHofstadter #ChristineBaranski #SitcomReels #Comedy",
        "comment_p1": "Sheldon acting like he didn't move out by choice 😂",
        "comment_p2": "Beverly never misses when roasting Sheldon 💀",
    },
    {
        "ep": 30,
        "hook_p1": "Sheldon Obsesses Over Fixing A Train",
        "hook_p2": "When Sheldon Loses Focus On Science",
        "title_p1": "[Part 1/2] Sheldon Gets Hooked On A Broken Train 😂",
        "title_p2": "[Part 2/2] Sheldon's Train Obsession Goes Too Far 💀",
        "yt_p1": "Sheldon Is Obsessed With Fixing A Model Locomotive 😂",
        "yt_p2": "Nobody Can Pull Sheldon Away From His Toy Train 💀",
        "caption_p1": "Hand Sheldon Cooper a broken miniature locomotive and watch every ounce of productivity vanish 🤣\n\nWhat's your weirdest hyperfixation? Drop it below 👇\n\n#TheBigBangTheory #SheldonCooper #Trains #SitcomVault #FunnyClips",
        "caption_p2": "Amy tries everything to get Sheldon back to work while he treats a toy train like NASA engineering 💀\n\nFollow @sitcomvaultdaily for daily laughs! 👇\n\n#TheBigBangTheory #JimParsons #AmyFarrahFowler #SitcomReels #TBBT",
        "comment_p1": "Train-obsessed Sheldon is undefeated 😂",
        "comment_p2": "At least Amy knows what she signed up for 💀",
    },
    {
        "ep": 31,
        "hook_p1": "Penny's Big Secret Leaks Out",
        "hook_p2": "Sheldon Ignores Everyone's Feelings 💀",
        "title_p1": "[Part 1/2] Penny's Surprise News Leaves Everyone Stunned 😳",
        "title_p2": "[Part 2/2] Sheldon Ruins The Big Announcement 💀",
        "yt_p1": "Penny Is Pregnant And Sheldon Makes It About Himself 😳",
        "yt_p2": "Sheldon Ignores Everyone's Feelings At The Worst Time 💀",
        "caption_p1": "The biggest surprise hits the gang and Sheldon reacts in the most Sheldon way possible 😳\n\nDid Sheldon cross the line in this scene? Tell us 👇\n\n#TheBigBangTheory #PennyHofstadter #SheldonCooper #SitcomVault #Comedy",
        "caption_p2": "Everyone tries to celebrate while Sheldon treats major life news like an inconvenience 💀\n\nWas Amy right to call him out? Vote below 👇\n\n#TheBigBangTheory #KaleyCuoco #JimParsons #SitcomReels #TBBT",
        "comment_p1": "Sheldon's timing is always catastrophically bad 😳",
        "comment_p2": "Good thing Amy puts him in his place right away 💀",
    },
    {
        "ep": 32,
        "hook_p1": "Sheldon Runs From The Camera",
        "hook_p2": "Why Sheldon Refuses To Be Filmed",
        "title_p1": "[Part 1/2] Sheldon Desperately Avoids The Camera 😂",
        "title_p2": "[Part 2/2] Sheldon's Hilarious Camera Ducking Skills 🤣",
        "yt_p1": "Sheldon Avoids Every Camera In The Room 😂",
        "yt_p2": "Why Sheldon Refuses To Appear In Penny's Video 🤣",
        "caption_p1": "Sheldon refuses to be caught on camera and turns simple dodging into slapstick comedy 😂\n\nAre you camera-shy like Sheldon? Comment below 👇\n\n#TheBigBangTheory #SheldonCooper #JimParsons #SitcomVault #FunnyMoments",
        "caption_p2": "Watch Sheldon invent physics-defying moves just to stay out of frame 🤣\n\nTag a friend who hides whenever someone pulls out a phone! 👇\n\n#TheBigBangTheory #PennyHofstadter #SitcomReels #ComedyClips #TBBT",
        "comment_p1": "Jim Parsons' physical comedy here is top tier 😂",
        "comment_p2": "The commitment to staying off-screen is unmatched 🤣",
    },
    {
        "ep": 33,
        "hook_p1": "Sheldon Thinks Beverly Came For Him",
        "hook_p2": "Beverly Breaks Sheldon's Heart 💀",
        "title_p1": "[Part 1/2] Sheldon Assumes Beverly Visited Just For Him 😂",
        "title_p2": "[Part 2/2] When Sheldon Realizes He Isn't The Favorite 💀",
        "yt_p1": "Sheldon Thought Beverly Came To Visit Only Him 😂",
        "yt_p2": "Sheldon Gets Humbling News About Beverly's Visit 💀",
        "caption_p1": "Sheldon assumes Leonard's mother came all this way for him—and gets a rude awakening 😂\n\nSheldon & Beverly's weird friendship is underrated! Agree? 👇\n\n#TheBigBangTheory #SheldonCooper #BeverlyHofstadter #SitcomVault #TBBT",
        "caption_p2": "Watching Sheldon's ego deflate in real time when Beverly ignores him is hilarious 💀\n\nFollow @sitcomvaultdaily for daily sitcom gold! 👇\n\n#TheBigBangTheory #ChristineBaranski #JimParsons #SitcomReels #Comedy",
        "comment_p1": "Sheldon really thought he replaced Leonard as her son 😂",
        "comment_p2": "Leonard silently enjoying this moment is everything 💀",
    },
    {
        "ep": 34,
        "hook_p1": "Law vs Friendship: Sheldon's Choice",
        "hook_p2": "Does Sheldon Betray His Friends? 😳",
        "title_p1": "[Part 1/2] Sheldon Torn Between Rules And Friendship 😳",
        "title_p2": "[Part 2/2] Sheldon Makes His Final Call 💀",
        "yt_p1": "Sheldon Struggles To Choose Between The Law And Friends 😳",
        "yt_p2": "Sheldon Finds A Genius Loophole To Help His Friends 💀",
        "caption_p1": "For once, Sheldon Cooper has to decide whether his obsession with rules beats loyalty to his friends 😳\n\nWhat would you pick in Sheldon's shoes? 👇\n\n#TheBigBangTheory #SheldonCooper #TBBT #SitcomVault #DramaComedy",
        "caption_p2": "Wait for the moment Sheldon finally picks a side—nobody saw that logic coming 💀\n\nAgree with Sheldon's choice? Drop a comment 👇\n\n#TheBigBangTheory #JimParsons #LeonardHofstadter #SitcomReels #FunnyMoments",
        "comment_p1": "Rulebook Sheldon fighting human Sheldon inside his own head 😳",
        "comment_p2": "When Sheldon actually bends a rule for his friends it's iconic ❤️",
    },
    {
        "ep": 35,
        "hook_p1": "Sheldon Shares His Nobel Glory",
        "hook_p2": "Wait For Sheldon's Big Moment ❤️",
        "title_p1": "[Part 1/2] Sheldon Refuses Glory Without Amy 🥺",
        "title_p2": "[Part 2/2] Sheldon's Most Loyal Moment For Amy ❤️",
        "yt_p1": "Sheldon Wants To Share Every Bit Of Glory With Amy 🥺",
        "yt_p2": "How Sheldon Stood Up For Amy's Credit On Their Work ❤️",
        "caption_p1": "Sheldon is handed the spotlight of a lifetime, yet refuses to move forward unless Amy gets equal credit 🥺❤️\n\nIs this Sheldon's greatest character growth moment? Vote 👇\n\n#TheBigBangTheory #Shamy #SheldonCooper #AmyFarrahFowler #SitcomVault",
        "caption_p2": "Even when chasing his lifelong dream, Sheldon protects Amy first ❤️🥺\n\nDrop a ❤️ for the Nobel-winning power couple! 👇\n\n#TheBigBangTheory #JimParsons #MayimBialik #SitcomReels #Wholesome",
        "comment_p1": "Season 1 Sheldon would never—look how far he came 🥺",
        "comment_p2": "Pure loyalty when it mattered most ❤️",
    },
    {
        "ep": 36,
        "hook_p1": "Sheldon Has A Schedule For Everything",
        "hook_p2": "When Planning Goes Off The Rails 🤣",
        "title_p1": "[Part 1/2] Sheldon Plans Every Second Of Life 🤣",
        "title_p2": "[Part 2/2] Nobody Out-Schedules Sheldon Cooper 💀",
        "yt_p1": "Sheldon Cooper Schedules Every Minute In Advance 🤣",
        "yt_p2": "What Happens When Sheldon's Master Schedule Breaks 💀",
        "caption_p1": "While everyone else wings it, Sheldon pulls out binders, timelines, and backup contingencies 🤣\n\nAre you a hyper-planner or chaos-winger? Be honest 👇\n\n#TheBigBangTheory #SheldonCooper #TBBT #SitcomVault #FunnyClips",
        "caption_p2": "Watch the gang try to keep up with Sheldon's absurdly detailed planning 💀\n\nFollow @sitcomvaultdaily for daily clips! 👇\n\n#TheBigBangTheory #JimParsons #SitcomReels #ComedyMoments #Sitcoms",
        "comment_p1": "Sheldon definitely has a contingency binder for his contingency binders 😂",
        "comment_p2": "Leonard's face every time Sheldon pulls out a chart 💀",
    },
    {
        "ep": 37,
        "hook_p1": "A Nobel Discovery At Their Wedding!",
        "hook_p2": "Sheldon & Amy Solve Physics Mid-Wedding",
        "title_p1": "[Part 1/2] Sheldon & Amy Make A Discovery At Their Wedding 😲",
        "title_p2": "[Part 2/2] Only Shamy Solves Physics On Their Wedding Day 🤣",
        "yt_p1": "Sheldon And Amy Invent Super Asymmetry At Their Wedding 😲",
        "yt_p2": "Waiters Watch Sheldon Do Math On His Wedding Day 🤣",
        "caption_p1": "Minutes before saying 'I do', Sheldon and Amy stumble onto the theory that changes their lives forever 😲❤️\n\nOnly on The Big Bang Theory would wedding nerves turn into physics! 👇\n\n#TheBigBangTheory #ShamyWedding #SheldonCooper #SitcomVault #TBBT",
        "caption_p2": "Penny trying to herd two Nobel geniuses down the aisle while they scribble equations on a mirror 🤣\n\nFavorite wedding moment on TBBT? Vote below 👇\n\n#TheBigBangTheory #AmyFarrahFowler #KaleyCuoco #SitcomReels #Comedy",
        "comment_p1": "Writing breakthrough equations on the bridal mirror is legendary 😲",
        "comment_p2": "Mark Hamill officiating later makes this episode 10/10 ❤️",
    },
    {
        "ep": 38,
        "hook_p1": "Sheldon's Brother Shows Rare Love",
        "hook_p2": "Georgie Reveals What He Did For Sheldon 🥺",
        "title_p1": "[Part 1/2] Sheldon's Brother Georgie Secretly Protected Him 🥺",
        "title_p2": "[Part 2/2] Georgie & Sheldon's Emotional Truce ❤️",
        "yt_p1": "How Sheldon's Brother Georgie Secretly Took Care Of Him 🥺",
        "yt_p2": "Sheldon Finally Understands His Older Brother Georgie ❤️",
        "caption_p1": "Sheldon always thought his brother Georgie resented him—until he learns what Georgie quietly sacrificed 🥺\n\nDid this scene hit way harder than expected? Tell us 👇\n\n#TheBigBangTheory #SheldonCooper #GeorgieCooper #SitcomVault #Wholesome",
        "caption_p2": "Jerry O'Connell as adult Georgie brought so much heart to this episode ❤️\n\nDrop a ❤️ for the Cooper brothers! 👇\n\n#TheBigBangTheory #YoungSheldon #TBBT #SitcomReels #Emotional",
        "comment_p1": "Watching Young Sheldon makes this scene hit 10x harder 🥺",
        "comment_p2": "Georgie carried the family quietly while Sheldon chased science ❤️",
    },
    {
        "ep": 39,
        "hook_p1": "Penny Admits Sheldon Is Her Favorite",
        "hook_p2": "Penny & Sheldon's Unmatched Bond ❤️",
        "title_p1": "[Part 1/2] Penny Confesses Sheldon Is One Of Her Favorites 😍",
        "title_p2": "[Part 2/2] Why Penny & Sheldon Are The Best Duo 🥺",
        "yt_p1": "Penny Admits Sheldon Is One Of Her Favorite People 😍",
        "yt_p2": "Why Penny And Sheldon Have The Best Friendship On TV 🥺",
        "caption_p1": "They started as total opposites across the hall, and now Penny admits Sheldon is her favorite person 😍\n\nIs Penny & Sheldon the best friendship in sitcom history? 👇\n\n#TheBigBangTheory #PennyAndSheldon #KaleyCuoco #SitcomVault #TBBT",
        "caption_p2": "Twelve seasons of soft kitty, sarcasm, and secret loyalty built this legendary friendship ❤️\n\nTag your chaotic best friend! 👇\n\n#TheBigBangTheory #JimParsons #SitcomReels #WholesomeMoments #Comedy",
        "comment_p1": "Penny & Sheldon's sibling energy carried the whole show 😍",
        "comment_p2": "Zero romance, 100% pure sitcom friendship perfection ❤️",
    },
    {
        "ep": 40,
        "hook_p1": "Penny & Beverly Become Besties!",
        "hook_p2": "Leonard Loses His Mind Over Penny & Mom 😂",
        "title_p1": "[Part 1/2] Penny & Beverly Team Up And Leonard Panics 😂",
        "title_p2": "[Part 2/2] Leonard Gets Jealous Of His Own Mom & Wife 💀",
        "yt_p1": "Penny And Beverly Hit It Off Making Leonard Jealous 😂",
        "yt_p2": "Leonard Can't Handle Penny Becoming Beverly's Favorite 💀",
        "caption_p1": "Leonard spent his entire life trying to impress Beverly, and Penny effortlessly wins her over in 5 minutes 😂\n\nPoor Leonard can never catch a break 💀 Thoughts? 👇\n\n#TheBigBangTheory #LeonardHofstadter #PennyHofstadter #SitcomVault #Comedy",
        "caption_p2": "Leonard watching his mom bond with Penny more than she ever bonded with him 😭\n\nFollow @sitcomvaultdaily for daily Big Bang Theory clips! 👇\n\n#TheBigBangTheory #BeverlyHofstadter #KaleyCuoco #SitcomReels #TBBT",
        "comment_p1": "Leonard's jaw hitting the floor when they started laughing 😂",
        "comment_p2": "Christine Baranski and Kaley Cuoco had hilarious chemistry 💀",
    },
]


def create_overlay_png(hook_text: str, out_png: Path) -> Path:
    w, h = 720, 1280
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Top hook pill in upper blur region (y=74..178)
    draw.rounded_rectangle(
        [36, 74, 684, 178],
        radius=22,
        fill=(15, 15, 20, 215),
        outline=(255, 204, 0, 230),
        width=3,
    )
    font = ImageFont.truetype(FONT_PATH, 30)
    lines = textwrap.wrap(hook_text, width=30)[:2]
    y_text = 126 - (len(lines) * 36) // 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((w - tw) // 2, y_text), line, font=font, fill=(255, 255, 255, 255))
        y_text += 38

    # Subtle channel handle pill right below main sharp video frame
    font_sm = ImageFont.truetype(FONT_PATH, 20)
    badge = "@SitcomVaultDaily"
    bb = draw.textbbox((0, 0), badge, font=font_sm)
    bw = bb[2] - bb[0]
    draw.rounded_rectangle(
        [(w - bw) // 2 - 16, 1088, (w + bw) // 2 + 16, 1122],
        radius=14,
        fill=(15, 15, 20, 185),
    )
    draw.text(((w - bw) // 2, 1094), badge, font=font_sm, fill=(255, 215, 64, 240))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def render_clip(task: dict) -> tuple[str, float]:
    src: Path = task["src"]
    dst: Path = task["dst"]
    ov: Path = task["ov"]

    if dst.exists() and dst.stat().st_size > 100_000:
        return dst.name, round(dst.stat().st_size / 1048576, 2)

    create_overlay_png(task["hook"], ov)
    cmd = [
        "ffmpeg", "-y",
        "-i", str(src),
        "-i", str(ov),
        "-filter_complex", "[0:v][1:v]overlay=0:0[v]",
        "-map", "[v]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "fast",
        "-crf", "27", "-maxrate", "950k", "-bufsize", "1900k",
        "-r", "30", "-g", "60", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart",
        str(dst),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not dst.exists():
        raise RuntimeError(f"FFmpeg failed for {src.name}: {res.stderr[-300:]}")
    return dst.name, round(dst.stat().st_size / 1048576, 2)


def get_duration(video_path: Path) -> float:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video_path)]
    p = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return round(float(json.loads(p.stdout)["format"]["duration"]), 2)


def main():
    OUT_REELS_DIR.mkdir(parents=True, exist_ok=True)
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)

    render_tasks = []
    for meta in EPISODES_METADATA:
        ep = meta["ep"]
        for part in (1, 2):
            matches = [
                p for p in SRC_REELS_DIR.glob(f"diepvo8265_{ep:02d}_part{part}_*.mp4")
                if "_transcoded" not in p.name and "_h264" not in p.name
            ]
            if not matches:
                print(f"[WARN] Missing source file for Ep {ep} Part {part}")
                continue
            src_file = matches[0]
            out_name = f"sitcom_b5_{ep:02d}_p{part}_{src_file.stem.split('_', 3)[-1][:45].strip()}.mp4"
            out_file = OUT_REELS_DIR / out_name
            ov_file = OVERLAY_DIR / f"ov_{ep:02d}_p{part}.png"

            render_tasks.append({
                "ep": ep,
                "part": part,
                "src": src_file,
                "dst": out_file,
                "ov": ov_file,
                "hook": meta[f"hook_p{part}"],
                "title": meta[f"title_p{part}"],
                "yt_title": meta[f"yt_p{part}"],
                "caption": meta[f"caption_p{part}"],
                "comment": meta[f"comment_p{part}"],
            })

    print(f"Rendering {len(render_tasks)} clips into {OUT_REELS_DIR}...")
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = {pool.submit(render_clip, t): t for t in render_tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            name, mb = fut.result()
            print(f"  [OK] Ep {t['ep']:02d} P{t['part']} -> {name} ({mb} MB)")

    # Append ONLY to instagram_queue.json (shared by Instagram + YouTube Sitcom Vault)
    with open(IG_QUEUE_FILE, "r", encoding="utf-8") as f:
        ig_data = json.load(f)

    existing_ids = {x.get("id") for x in ig_data.get("queue", [])}
    existing_files = {x.get("file_name") for x in ig_data.get("queue", [])}
    cur_idx = max([x.get("queue_index", 0) for x in ig_data.get("queue", [])], default=0) + 1
    start_dt = datetime(2026, 12, 13, 19, 30)

    added = 0
    for t in render_tasks:
        item_id = f"sitcom_b5_{t['ep']:02d}_p{t['part']}"
        fn = t["dst"].name
        if item_id in existing_ids or fn in existing_files:
            continue

        sched_str = (start_dt + timedelta(days=added)).strftime("%Y-%m-%d %H:%M")
        dur = get_duration(t["dst"])

        entry = {
            "queue_index": cur_idx,
            "id": item_id,
            "show": "The Big Bang Theory",
            "local_path": str(t["dst"]).replace("\\", "/"),
            "file_name": fn,
            "title": t["title"],
            "caption": t["caption"],
            "status": "approved_for_publishing",
            "scheduled_for": sched_str,
            "instagram_media_id": None,
            "instagram_code": None,
            "instagram_url": None,
            "posted_at": None,
            "facebook_status": "disabled",
            "youtube_title": t["yt_title"],
            "format_version": "v3_banner_h264",
            "hook_text": t["hook"],
            "first_comment": t["comment"],
            "trim_start": None,
            "trim_end": None,
            "duration": dur,
        }
        ig_data["queue"].append(entry)
        existing_ids.add(item_id)
        existing_files.add(fn)
        cur_idx += 1
        added += 1

    ig_data["total_items"] = len(ig_data["queue"])
    ig_data["pending_items"] = sum(1 for x in ig_data["queue"] if x.get("status") != "posted" and not x.get("instagram_media_id"))
    ig_data["posted_items"] = sum(1 for x in ig_data["queue"] if x.get("status") == "posted" or x.get("instagram_media_id"))
    ig_data["last_updated"] = datetime.now().isoformat()

    with open(IG_QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(ig_data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Sitcom Batch 5 ready: Added {added} items | Total: {ig_data['total_items']} | IG Pending: {ig_data['pending_items']}")


if __name__ == "__main__":
    main()
