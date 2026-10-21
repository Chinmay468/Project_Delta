import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime, timedelta

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = Path(r"D:\Media\shorts\diepvo8265_reels")
OUT_DIR = ROOT / "cloud_upload_3weeks_sitcom"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Define the 24 parts
BATCH_DEFINITIONS = [
    # Episode 8: Penny uses Beverly to get back at Leonard
    {
        "batch": 4, "ep": 8, "part": 1,
        "src_rel": "diepvo8265_08_part1_Penny uses Beverly to get back at Leonard.mp4",
        "start": 12.0, "end": 37.0,
        "filename": "batch4_part1_leonard_mom_book_25s.mp4",
        "title": "[Part 1/4] Leonard finds out about his mom's book 💀",
        "caption": "Penny bought Beverly's book for psych class and it contains every single embarrassing story from Leonard's childhood 💀\n\nWould you ever read a psychology book written about your partner? 👇\n\n#TheBigBangTheory #LeonardHofstadter #PennyHofstadter #BeverlyHofstadter #SitcomReels #Comedy",
        "comment": "Beverly Hofstadter is the ultimate cold-blooded academic parent 😂 Agree or disagree? 👇"
    },
    {
        "batch": 4, "ep": 8, "part": 2,
        "src_rel": "diepvo8265_08_part1_Penny uses Beverly to get back at Leonard.mp4",
        "start": 39.0, "end": 60.5,
        "filename": "batch4_part2_easter_hunt_no_eggs_22s.mp4",
        "title": "[Part 2/4] The cruelest childhood experiment ever 😭",
        "caption": "An Easter egg hunt with zero eggs just to see how long Leonard would keep searching?! 😭 Beverly was testing human endurance!\n\nWhat's the most savage thing Beverly ever did to Leonard? Drop your thoughts 👇\n\n#TheBigBangTheory #SheldonCooper #LeonardHofstadter #SitcomVault #FunnyMoments #Sitcoms",
        "comment": "Searching for Easter eggs until June is unhinged 💀 Did you feel bad for young Leonard? 👇"
    },
    {
        "batch": 4, "ep": 8, "part": 3,
        "src_rel": "diepvo8265_08_part2_Penny uses Beverly to get back at Leonard.mp4",
        "start": 0.0, "end": 24.0,
        "filename": "batch4_part3_leonard_guilt_trip_24s.mp4",
        "title": "[Part 3/4] Leonard manipulating Penny for takeout 💀",
        "caption": "Leonard weaponizing his childhood sadness to get extended edition Hobbit and takeout from Penny 😭\n\nCan you blame Leonard for milking it just a little bit? Let's settle this 👇\n\n#TheBigBangTheory #LeonardHofstadter #PennyHofstadter #SitcomReels #JimParsons #Comedy",
        "comment": "Leonard really said 'on account of how sad I am' with a completely straight face 💀"
    },
    {
        "batch": 4, "ep": 8, "part": 4,
        "src_rel": "diepvo8265_08_part2_Penny uses Beverly to get back at Leonard.mp4",
        "start": 53.0, "end": 79.0,
        "filename": "batch4_part4_beverly_calls_leonard_26s.mp4",
        "title": "[Part 4/4] Penny calls Beverly to bust Leonard 💀",
        "caption": "Penny dialed Beverly directly to surprise Leonard and Beverly immediately called out his emotional manipulation 💀\n\nPenny calling Beverly is top tier girlfriend revenge 😂 What would you do in Leonard's shoes? 👇\n\n#TheBigBangTheory #BeverlyHofstadter #LeonardHofstadter #Penny #SitcomVault #ComedyClips",
        "comment": "'I understand you have been whining about my parenting' 💀 Christine Baranski is an absolute legend!"
    },

    # Episode 9: Bernadette forms a secret girls club
    {
        "batch": 5, "ep": 9, "part": 1,
        "src_rel": "diepvo8265_09_part1_Bernadette forms a secret girls club.mp4",
        "start": 0.0, "end": 28.5,
        "filename": "batch5_part1_amish_barn_raising_28s.mp4",
        "title": "[Part 1/4] Sheldon's idea of helping out 💀",
        "caption": "Everyone is sweating building the playhouse and Sheldon is giving facts about traditional Amish barn raising 😭\n\nWe all have that one friend who 'supervises' instead of actually working 😂 Tag them below! 👇\n\n#TheBigBangTheory #SheldonCooper #HowardWolowitz #LeonardHofstadter #SitcomReels #Comedy",
        "comment": "Fun fact: giving facts does not drive screws into wood 😂 Classic Sheldon Cooper!"
    },
    {
        "batch": 5, "ep": 9, "part": 2,
        "src_rel": "diepvo8265_09_part1_Bernadette forms a secret girls club.mp4",
        "start": 48.0, "end": 75.0,
        "filename": "batch5_part2_bernadette_hiding_playhouse_27s.mp4",
        "title": "[Part 2/4] Bernadette's secret hideout confessed 😭",
        "caption": "Bernadette has been telling Howard she has to work late just to sit alone in the backyard playhouse for an hour 😭\n\nEvery parent watching completely understands Bernadette's logic here 😂 Do you blame her? 👇\n\n#TheBigBangTheory #BernadetteRostenkowski #PennyHofstadter #SitcomVault #FunnyMoments #Sitcoms",
        "comment": "Sitting alone in a toy house with silence is luxury parenting 💀 Relatable or ridiculous? 👇"
    },
    {
        "batch": 5, "ep": 9, "part": 3,
        "src_rel": "diepvo8265_09_part2_Bernadette forms a secret girls club.mp4",
        "start": 12.0, "end": 41.0,
        "filename": "batch5_part3_amy_discovers_secret_club_29s.mp4",
        "title": "[Part 3/4] Amy catches Penny red-handed 🍷💀",
        "caption": "Penny tried sneaking into the playhouse with a bag full of wine and Amy immediately intercepted her 💀\n\n'Just running errands... with a bag full of wine?!' 😂 Amy's detective radar never fails! 👇\n\n#TheBigBangTheory #AmyFarrahFowler #Penny #Bernadette #SitcomReels #ComedyClips",
        "comment": "'It's got to stay hydrated' is the best excuse for a bag full of wine ever recorded 🍷💀"
    },
    {
        "batch": 5, "ep": 9, "part": 4,
        "src_rel": "diepvo8265_09_part2_Bernadette forms a secret girls club.mp4",
        "start": 41.0, "end": 65.0,
        "filename": "batch5_part4_amy_secret_club_initiation_24s.mp4",
        "title": "[Part 4/4] Amy will do anything to join the secret club 💀",
        "caption": "Amy finding out there is a secret club and immediately volunteering for a humiliating initiation 😭\n\nAmy's desperation to be in the cool kids group is both hilarious and heartwarming 😂 Agree? 👇\n\n#TheBigBangTheory #AmyFarrahFowler #PennyHofstadter #Bernadette #SitcomVault #Comedy",
        "comment": "'Is there a humiliating initiation? Because I would literally do anything' 💀 Peak Amy energy!"
    },

    # Episode 10: Leonard is away on a business trip, and Sheldon shares
    {
        "batch": 6, "ep": 10, "part": 1,
        "src_rel": "diepvo8265_10_part1_Leonard is away on a business trip, and Sheldon shares.mp4",
        "start": 0.0, "end": 26.0,
        "filename": "batch6_part1_back_to_future_cases_26s.mp4",
        "title": "[Part 1/4] Sheldon calls Leonard over DVD cases 💀",
        "caption": "Leonard is literally on a boat in the middle of a storm and Sheldon calls him because the DVD cases were switched 😭\n\nWould you have answered Sheldon's call in the middle of a storm? 👇\n\n#TheBigBangTheory #SheldonCooper #LeonardHofstadter #SitcomReels #BackToTheFuture #Comedy",
        "comment": "Back to the Future 2 in the Back to the Future 3 case is a code red emergency in Sheldon's world 💀"
    },
    {
        "batch": 6, "ep": 10, "part": 2,
        "src_rel": "diepvo8265_10_part1_Leonard is away on a business trip, and Sheldon shares.mp4",
        "start": 43.0, "end": 67.0,
        "filename": "batch6_part2_sleeping_in_pennys_bed_24s.mp4",
        "title": "[Part 2/4] Sheldon can't sleep alone 😭",
        "caption": "With Leonard out of town, Sheldon gets lonely and ends up crawling into Penny's bed for comfort 😭\n\nSheldon and Penny's sibling bond is secretly the best friendship in sitcom history ❤️ Agree or disagree? 👇\n\n#TheBigBangTheory #SheldonCooper #PennyHofstadter #SitcomVault #FunnyMoments #Sitcoms",
        "comment": "'I like having a warm body next to me' 💀 Penny's face of pure defeat is priceless!"
    },
    {
        "batch": 6, "ep": 10, "part": 3,
        "src_rel": "diepvo8265_10_part2_Leonard is away on a business trip, and Sheldon shares.mp4",
        "start": 0.0, "end": 25.0,
        "filename": "batch6_part3_sheldon_relationship_struggle_25s.mp4",
        "title": "[Part 3/4] Sheldon's rare honest confession 🥺",
        "caption": "A rare moment of vulnerability where Sheldon explains how exhausting social interactions and romance are for his brain 🥺\n\nJim Parsons played these quiet dramatic moments so brilliantly ❤️ Drop your thoughts below 👇\n\n#TheBigBangTheory #SheldonCooper #JimParsons #SitcomVault #WholesomeMoments #Sitcoms",
        "comment": "Behind all the quirks, Sheldon's struggle to connect is so human 🥺 What do you think? 👇"
    },
    {
        "batch": 6, "ep": 10, "part": 4,
        "src_rel": "diepvo8265_10_part2_Leonard is away on a business trip, and Sheldon shares.mp4",
        "start": 25.0, "end": 47.0,
        "filename": "batch6_part4_sheldon_pillow_talk_22s.mp4",
        "title": "[Part 4/4] Sheldon and Penny's wholesome dynamic ❤️",
        "caption": "Late night heart-to-heart between Sheldon and Penny showing why their chemistry carried the show for 12 seasons ❤️\n\nWho had better chemistry: Sheldon & Penny or Sheldon & Amy? Settle the debate 👇\n\n#TheBigBangTheory #SheldonAndPenny #PennyHofstadter #SheldonCooper #SitcomReels #Sitcoms",
        "comment": "Penny was the only person on earth who truly knew how to handle Sheldon Cooper 👏"
    },

    # Episode 11: Sheldon and Amy's first kiss
    {
        "batch": 7, "ep": 11, "part": 1,
        "src_rel": "diepvo8265_11_part1_Sheldon and Amys first kiss.mp4",
        "start": 0.0, "end": 26.0,
        "filename": "batch7_part1_valentine_train_trip_26s.mp4",
        "title": "[Part 1/4] Sheldon ruins Valentine's Day for trains 🚞💀",
        "caption": "Amy booked a romantic Napa train trip for Valentine's Day and Sheldon completely deserted her to geek out over locomotives 💀\n\nWould you have lasted 5 minutes on this date with Sheldon? 👇\n\n#TheBigBangTheory #SheldonCooper #AmyFarrahFowler #Shamy #SitcomReels #Comedy",
        "comment": "Picking trains over a romantic dinner is peak Sheldon Cooper behavior 🚞💀"
    },
    {
        "batch": 7, "ep": 11, "part": 2,
        "src_rel": "diepvo8265_11_part1_Sheldon and Amys first kiss.mp4",
        "start": 36.0, "end": 61.0,
        "filename": "batch7_part2_grape_juice_burned_25s.mp4",
        "title": "[Part 2/4] 'Grape juice that burned!' 🍷🤣",
        "caption": "Amy demands romance, so Sheldon angrily pours wine and calls it 'grape juice that burned' 😭\n\nOnly Sheldon could turn romance into an aggressive science demonstration 😂 Thoughts? 👇\n\n#TheBigBangTheory #SheldonCooper #AmyFarrahFowler #SitcomVault #FunnyMoments #Sitcoms",
        "comment": "'Grape juice that burned' is officially what I'm calling wine for the rest of my life 🍷😂"
    },
    {
        "batch": 7, "ep": 11, "part": 3,
        "src_rel": "diepvo8265_11_part1_Sheldon and Amys first kiss.mp4",
        "start": 61.0, "end": 83.0,
        "filename": "batch7_part3_first_kiss_legendary_22s.mp4",
        "title": "[Part 3/4] Sheldon and Amy's legendary first kiss 😳❤️",
        "caption": "Sheldon started kissing Amy out of pure spite—and then realized he actually liked it 😳❤️\n\nIs this the best romantic moment in the entire run of The Big Bang Theory? Vote below! 👇\n\n#TheBigBangTheory #Shamy #FirstKiss #SheldonCooper #AmyFarrahFowler #SitcomReels",
        "comment": "The moment Sheldon's eyes soften and he leans in for real gets me every single time 🥺❤️"
    },
    {
        "batch": 7, "ep": 11, "part": 4,
        "src_rel": "diepvo8265_11_part2_Sheldon and Amys first kiss.mp4",
        "start": 0.0, "end": 24.0,
        "filename": "batch7_part4_engine_room_invite_24s.mp4",
        "title": "[Part 4/4] Sheldon invites Amy to the engine room 🚞🥺",
        "caption": "After the kiss, Sheldon actually invites Amy to come to the engine room with him. In Sheldon language, that is true love 🚞❤️\n\nHow did you react when you first watched this episode air? Drop a comment 👇\n\n#TheBigBangTheory #SheldonCooper #AmyFarrahFowler #SitcomVault #WholesomeMoments #Sitcoms",
        "comment": "Inviting someone to the engine room is Sheldon's equivalent of a marriage proposal 💍🚞"
    },

    # Episode 12: Sheldon's sweater punishment for Leonard
    {
        "batch": 8, "ep": 12, "part": 1,
        "src_rel": "diepvo8265_12_part1_Sheldons sweater punishment for Leonard.mp4",
        "start": 12.0, "end": 38.0,
        "filename": "batch8_part1_itchy_sweater_challenge_26s.mp4",
        "title": "[Part 1/4] Sheldon's itchy sweater punishment begins 💀",
        "caption": "Sheldon makes Leonard wear an unwashed itchy wool sweater with nothing underneath to feel his mental agony 💀\n\nWould you have agreed to this sweater challenge to shut Sheldon up? 👇\n\n#TheBigBangTheory #SheldonCooper #LeonardHofstadter #SitcomReels #ComedyClips #Sitcoms",
        "comment": "If that sweater shuts Sheldon up, Leonard could make billions selling it 😂 Agree? 👇"
    },
    {
        "batch": 8, "ep": 12, "part": 2,
        "src_rel": "diepvo8265_12_part1_Sheldons sweater punishment for Leonard.mp4",
        "start": 55.0, "end": 80.0,
        "filename": "batch8_part2_video_store_owner_died_25s.mp4",
        "title": "[Part 2/4] Leonard discovers the owner is dead 😭",
        "caption": "Leonard tracked down the video store owner only to find out he passed away peacefully years ago 😭\n\nSheldon still insisting on reimbursing the next of kin is peak torment 💀 Thoughts? 👇\n\n#TheBigBangTheory #LeonardHofstadter #SheldonCooper #SitcomVault #FunnyMoments #Sitcoms",
        "comment": "'I am happy to report that he died peacefully in his sleep' 💀 Leonard's delivery is gold!"
    },
    {
        "batch": 8, "ep": 12, "part": 3,
        "src_rel": "diepvo8265_12_part2_Sheldons sweater punishment for Leonard.mp4",
        "start": 15.0, "end": 40.0,
        "filename": "batch8_part3_sweater_made_of_bees_25s.mp4",
        "title": "[Part 3/4] 'Is that sweater made of bees?!' 🐝💀",
        "caption": "Penny sees Leonard's burning red skin from the itchy sweater: 'Is that sweater made of bees?!' 🐝😭\n\nLeonard's refusal to admit defeat even while covered in hives is iconic stubbornness 😂 Agree? 👇\n\n#TheBigBangTheory #PennyHofstadter #LeonardHofstadter #SitcomReels #FunnyMoments #Comedy",
        "comment": "'Is that sweater made of bees?' is one of Penny's top 5 funniest lines ever 🐝💀"
    },
    {
        "batch": 8, "ep": 12, "part": 4,
        "src_rel": "diepvo8265_12_part2_Sheldons sweater punishment for Leonard.mp4",
        "start": 54.0, "end": 80.0,
        "filename": "batch8_part4_seven_year_revenge_revealed_26s.mp4",
        "title": "[Part 4/4] Sheldon's 7-year revenge plot revealed 💀",
        "caption": "Leonard suffered for days in the sweater only for Sheldon to reveal he paid the late fee 7 years ago 💀\n\nIs this the most diabolical thing Sheldon Cooper has ever pulled off? Vote below 👇\n\n#TheBigBangTheory #SheldonCooper #LeonardHofstadter #SitcomVault #PlotTwist #Sitcoms",
        "comment": "Leonard's brain completely short-circuiting at the end is pure acting perfection 😂 7 years!"
    },

    # Episode 13: Clueless Stuart
    {
        "batch": 9, "ep": 13, "part": 1,
        "src_rel": "diepvo8265_13_part1_Clueless Stuart.mp4",
        "start": 0.0, "end": 24.0,
        "filename": "batch9_part1_scientific_american_interview_24s.mp4",
        "title": "[Part 1/4] Sheldon's logic on magazine interviews 💀",
        "caption": "Sheldon: 'I like the part where I talk. I do not like the part where the other man talks.' 💀\n\nWe all know someone with this exact conversation style 😂 Tag them below! 👇\n\n#TheBigBangTheory #SheldonCooper #AmyFarrahFowler #SitcomReels #JimParsons #Comedy",
        "comment": "Sheldon summarizing 90% of podcast hosts in one sentence 💀 Agree or disagree? 👇"
    },
    {
        "batch": 9, "ep": 13, "part": 2,
        "src_rel": "diepvo8265_13_part1_Clueless Stuart.mp4",
        "start": 24.0, "end": 44.0,
        "filename": "batch9_part2_dropped_churro_rule_england_20s.mp4",
        "title": "[Part 2/4] 'You do not have what it takes to rule England' 😭",
        "caption": "'If you cry when you drop your churro, you do not have what it takes to rule England!'  churro logic by Sheldon Cooper 😭\n\nSheldon holding a grudge against a random kid at Disneyland for 20 years is legendary 😂 Thoughts? 👇\n\n#TheBigBangTheory #SheldonCooper #Disneyland #SitcomVault #FunnyMoments #Sitcoms",
        "comment": "Dropping a churro is legitimate heartbreak, I'm siding with the kid here 😭 Churro supremacy!"
    },
    {
        "batch": 9, "ep": 13, "part": 3,
        "src_rel": "diepvo8265_13_part1_Clueless Stuart.mp4",
        "start": 47.0, "end": 69.0,
        "filename": "batch9_part3_leonard_omitted_from_paper_22s.mp4",
        "title": "[Part 3/4] Leonard omitted from his own scientific paper 💀",
        "caption": "Scientific American wrote a glowing article about the physics paper and completely omitted Leonard's name 💀\n\nHow would you handle finding out your work partner got 100% of the glory? 👇\n\n#TheBigBangTheory #LeonardHofstadter #SheldonCooper #SitcomReels #ComedyClips #Sitcoms",
        "comment": "Leonard's reaction of pure heartbreak is so real 😭 Would you confront the magazine? 👇"
    },
    {
        "batch": 9, "ep": 13, "part": 4,
        "src_rel": "diepvo8265_13_part2_Clueless Stuart.mp4",
        "start": 36.0, "end": 61.0,
        "filename": "batch9_part4_gang_roasts_leonard_at_dinner_25s.mp4",
        "title": "[Part 4/4] The gang roasts Leonard at dinner 💀",
        "caption": "'And a special hello to Leonard, who needs to be mentioned by name!' 💀 The gang never misses a chance to roast Leonard!\n\nWho gives the best roasts in The Big Bang Theory: Howard, Penny, or Sheldon? Settle it 👇\n\n#TheBigBangTheory #HowardWolowitz #LeonardHofstadter #Bernadette #SitcomVault #Comedy",
        "comment": "Howard Wolowitz always knows exactly how to pour salt in the wound 😂 Classic Howard!"
    }
]

def render_clips():
    print(f"\n{'='*70}\nRENDERING 24 REELS (BATCHES 4-9) FOR 3-WEEK INVENTORY\n{'='*70}\n")
    rendered_items = []

    for idx, item in enumerate(BATCH_DEFINITIONS):
        src_path = SOURCE_DIR / item["src_rel"]
        out_path = OUT_DIR / item["filename"]

        print(f"[{idx+1}/24] Rendering {item['filename']} ({item['start']}s -> {item['end']}s, dur={round(item['end']-item['start'], 1)}s)...")

        if not out_path.exists() or out_path.stat().st_size < 1000:
            cmd = [
                "ffmpeg", "-y",
                "-ss", str(item["start"]),
                "-to", str(item["end"]),
                "-i", str(src_path),
                "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "128k",
                "-avoid_negative_ts", "make_zero",
                str(out_path)
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                print(f"  [ERROR] FFmpeg failed for {item['filename']}: {res.stderr[-200:]}")
                sys.exit(1)

        size_mb = out_path.stat().st_size / (1024 * 1024)
        print(f"  -> Successfully created: {out_path.name} ({size_mb:.2f} MB)")
        item["local_path"] = str(out_path).replace("\\", "/")
        item["file_size_mb"] = round(size_mb, 2)
        item["duration"] = round(item["end"] - item["start"], 1)
        rendered_items.append(item)

    print(f"\n[+] All 24 clips rendered cleanly in: {OUT_DIR}")
    return rendered_items

def update_queues(rendered_items):
    print(f"\n{'='*70}\nUPDATING QUEUES FOR INSTAGRAM & FACEBOOK (24 DAYS)\n{'='*70}\n")

    # 1. Update Instagram Queue
    ig_path = ROOT / "data" / "instagram_queue.json"
    with open(ig_path, "r", encoding="utf-8") as f:
        ig_data = json.load(f)

    existing_ig_files = {x.get("file_name") for x in ig_data["queue"]}
    start_ig_date = datetime(2026, 10, 23, 19, 30)

    added_ig = 0
    cur_idx = len(ig_data["queue"]) + 1
    for i, it in enumerate(rendered_items):
        fn = it["filename"]
        if fn in existing_ig_files:
            continue

        sched_dt = start_ig_date + timedelta(days=i)
        sched_str = sched_dt.strftime("%Y-%m-%d %H:%M")

        entry = {
            "queue_index": cur_idx,
            "id": f"diepvo8265_{it['ep']:02d}_p{it['part']}_{it['filename'].split('.')[0]}",
            "show": "The Big Bang Theory",
            "local_path": it["local_path"],
            "file_name": fn,
            "title": it["title"],
            "caption": it["caption"],
            "status": "approved_for_publishing",
            "scheduled_for": sched_str,
            "instagram_media_id": None,
            "instagram_code": None,
            "instagram_url": None,
            "posted_at": None,
            "facebook_scheduled_for": (datetime(2026, 10, 25, 14, 0) + timedelta(days=i)).strftime("%Y-%m-%d %H:%M"),
            "facebook_status": "pending",
            "youtube_title": it["title"].replace("[Part 1/4] ", "").replace("[Part 2/4] ", "").replace("[Part 3/4] ", "").replace("[Part 4/4] ", ""),
            "format_version": "v2",
            "hook_text": None,
            "first_comment": it["comment"],
            "trim_start": None,
            "trim_end": None,
            "duration": it["duration"]
        }
        ig_data["queue"].append(entry)
        existing_ig_files.add(fn)
        cur_idx += 1
        added_ig += 1

    ig_data["total_items"] = len(ig_data["queue"])
    ig_data["last_updated"] = datetime.now().isoformat()
    with open(ig_path, "w", encoding="utf-8") as f:
        json.dump(ig_data, f, indent=2, ensure_ascii=False)
    print(f"Added {added_ig} new items to data/instagram_queue.json! (Total: {ig_data['total_items']})")

    # 2. Update Facebook Queue
    fb_path = ROOT / "data" / "facebook_queue.json"
    with open(fb_path, "r", encoding="utf-8") as f:
        fb_data = json.load(f)

    existing_fb_files = {x.get("file_name") for x in fb_data["queue"]}
    start_fb_date = datetime(2026, 10, 25, 14, 0)

    added_fb = 0
    cur_fb_idx = len(fb_data["queue"]) + 1
    for i, it in enumerate(rendered_items):
        fn = it["filename"]
        if fn in existing_fb_files:
            continue

        sched_dt = start_fb_date + timedelta(days=i)
        sched_str = sched_dt.strftime("%Y-%m-%d %H:%M")

        fb_entry = {
            "queue_index": cur_fb_idx,
            "id": f"diepvo8265_{it['ep']:02d}_p{it['part']}_{it['filename'].split('.')[0]}",
            "show": "The Big Bang Theory",
            "local_path": it["local_path"],
            "file_name": fn,
            "title": it["title"],
            "caption": it["caption"],
            "scheduled_for": sched_str,
            "facebook_scheduled_for": sched_str,
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": it["duration"]
        }
        fb_data["queue"].append(fb_entry)
        existing_fb_files.add(fn)
        cur_fb_idx += 1
        added_fb += 1

    fb_data["total_items"] = len(fb_data["queue"])
    fb_data["pending_items"] = sum(1 for x in fb_data["queue"] if x.get("status") != "posted" and not x.get("facebook_video_id"))
    with open(fb_path, "w", encoding="utf-8") as f:
        json.dump(fb_data, f, indent=2, ensure_ascii=False)
    print(f"Added {added_fb} new items to data/facebook_queue.json! (Total: {fb_data['total_items']}, Pending: {fb_data['pending_items']})")

def main():
    rendered_items = render_clips()
    update_queues(rendered_items)

if __name__ == "__main__":
    main()
