"""
Sitcom Vault Batch 4 Generator (Episodes 14-25, 24 Reels)
=========================================================
Indexes 24 pre-rendered reels from D:\\Media\\shorts\\diepvo8265_reels into:
- data/instagram_queue.json
- data/facebook_queue.json
Uploads media assets to GitHub Release `sitcom-vault-batch4` for cloud runners.
"""

import sys
import io
import json
import subprocess
from pathlib import Path
from datetime import datetime, timedelta

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

ROOT = Path(__file__).resolve().parent.parent
REELS_DIR = Path(r"D:\Media\shorts\diepvo8265_reels")
IG_QUEUE_FILE = ROOT / "data" / "instagram_queue.json"
FB_QUEUE_FILE = ROOT / "data" / "facebook_queue.json"

EPISODES_METADATA = [
    {
        "ep": 14,
        "title_p1": "[Part 1/2] Sheldon & Amy's Birthday Plans Interrupted 🤣",
        "title_p2": "[Part 2/2] Sheldon's Birthday Surprise Goes Wrong 💀",
        "caption_p1": "Sheldon and Amy's intimate birthday celebration gets completely derailed by unexpected visitors 💀\n\nWould you have forgiven Sheldon for this? Drop your thoughts 👇\n\n#TheBigBangTheory #SheldonCooper #AmyFarrahFowler #Shamy #SitcomVault #Comedy",
        "caption_p2": "The pure chaos of Sheldon trying to manage social expectations on a birthday is comedy gold 😂\n\nTag a friend who acts just like Sheldon on their birthday 👇\n\n#TheBigBangTheory #JimParsons #SheldonCooper #SitcomReels #FunnyMoments",
        "comment_p1": "Sheldon's face when the doorbell rings is pure defeat 💀",
        "comment_p2": "Shamy moments are either heartwarming or completely unhinged 😂"
    },
    {
        "ep": 15,
        "title_p1": "[Part 1/2] Sheldon Says 'I Love You' For The First Time 🥺❤️",
        "title_p2": "[Part 2/2] Amy's Heart Melting Confession 😭❤️",
        "caption_p1": "After years of waiting, Sheldon Cooper finally says the words Amy Farrah Fowler waited a lifetime to hear 🥺❤️\n\nIs this the top emotional moment in Big Bang Theory history? Vote below 👇\n\n#TheBigBangTheory #Shamy #SheldonAndAmy #ILoveYou #SitcomVault #WholesomeMoments",
        "caption_p2": "Amy's reaction to Sheldon saying 'I love you' will never fail to make us cry 😭❤️\n\nShare this with someone who loves Shamy as much as we do! 👇\n\n#TheBigBangTheory #AmyFarrahFowler #SheldonCooper #SitcomReels #Romance #Comedy",
        "comment_p1": "Jim Parsons and Mayim Bialik delivered this scene with 100% perfection 🥺",
        "comment_p2": "Years of character development led up to this exact moment ❤️"
    },
    {
        "ep": 16,
        "title_p1": "[Part 1/2] Meeting Their Idol Gone Totally Wrong 🤣",
        "title_p2": "[Part 2/2] When Sheldon Meets His Hero 💀",
        "caption_p1": "Leonard takes Sheldon to meet their childhood scientific idol, but Sheldon's zero-filter personality immediately creates chaos 💀\n\nWould you let Sheldon introduce you to your hero? 😂 Settle it 👇\n\n#TheBigBangTheory #LeonardHofstadter #SheldonCooper #SitcomVault #FunnyClips #Sitcoms",
        "caption_p2": "Sheldon asking the most inappropriate questions to an established scientific legend is vintage Cooper 😂\n\nWhat would you do if your friend embarrassed you like this? 👇\n\n#TheBigBangTheory #JimParsons #JohnnyGalecki #ComedyReels #SitcomVault",
        "comment_p1": "Leonard's internal screaming is audible through his eyes 💀",
        "comment_p2": "Never bring Sheldon Cooper to a formal meeting 😂"
    },
    {
        "ep": 17,
        "title_p1": "[Part 1/2] Amy Touches Sheldon's Heart On Christmas 😍",
        "title_p2": "[Part 2/2] Sheldon's Unexpected Christmas Reaction 🎁😭",
        "caption_p1": "Sheldon hates Christmas obligations, but Amy Farrah Fowler figures out the one gift that cracks his emotional armor 😍🎁\n\nWho gave the best gifts across all 12 seasons of TBBT? 👇\n\n#TheBigBangTheory #ChristmasSpecial #SheldonCooper #AmyFarrahFowler #SitcomVault",
        "caption_p2": "Sheldon's sincere gratitude when he receives something deeply meaningful is the sweetest thing in the world 🥺❤️\n\nAgree or disagree? Drop a comment below 👇\n\n#TheBigBangTheory #Shamy #SitcomReels #ChristmasVibes #FunnyMoments",
        "comment_p1": "Amy always understood Sheldon better than anyone else in the group ❤️",
        "comment_p2": "The gift that broke Sheldon's spite plan 😂"
    },
    {
        "ep": 18,
        "title_p1": "[Part 1/2] Leonard Regrets Asking For It 🤣",
        "title_p2": "[Part 2/2] Leonard Learns The Hard Way 💀",
        "caption_p1": "Leonard pushes for an honest answer from Sheldon and immediately regrets ever opening his mouth 💀\n\nRule #1 of living with Sheldon Cooper: Never ask for honesty 😂 Agree? 👇\n\n#TheBigBangTheory #LeonardHofstadter #SheldonCooper #RoommateAgreement #SitcomVault",
        "caption_p2": "Leonard's endless patience with Sheldon deserves a Nobel Peace Prize on its own 😭\n\nCould you survive 1 month as Sheldon's roommate? Be honest 👇\n\n#TheBigBangTheory #JohnnyGalecki #JimParsons #SitcomReels #ComedyClips",
        "comment_p1": "Leonard really walked right into that one 💀",
        "comment_p2": "Living with Sheldon is an Olympic endurance sport 😂"
    },
    {
        "ep": 19,
        "title_p1": "[Part 1/2] Sheldon Gets Jealous When Kripke Hits On Amy 😂",
        "title_p2": "[Part 2/2] Sheldon Defending Amy Against Kripke 💀",
        "caption_p1": "Barry Kripke starts flirting with Amy and Sheldon's possessive instincts kick in with full force 😂\n\nBarry Kripke vs Sheldon Cooper: Who has the better roasts? 👇\n\n#TheBigBangTheory #BarryKripke #SheldonCooper #Shamy #SitcomVault #Comedy",
        "caption_p2": "Sheldon trying to assert dominance over Kripke using scientific superiority is top tier comedy 💀\n\nTag a TBBT fan who loves Kripke's scenes 👇\n\n#TheBigBangTheory #JohnRossBowie #JimParsons #SitcomReels #FunnyMoments",
        "comment_p1": "Kripke knowing exactly how to get under Sheldon's skin is art 😂",
        "comment_p2": "Jealous Sheldon is the funniest Sheldon 💀"
    },
    {
        "ep": 20,
        "title_p1": "[Part 1/2] Amy Writes A Novel Inspired By Sheldon 😂",
        "title_p2": "[Part 2/2] Sheldon Discovers Amy's Secret Book 📖💀",
        "caption_p1": "Amy writes romantic fan fiction where the dashing hero is suspiciously identical to Sheldon Cooper 😂\n\nPenny reading Amy's romantic fiction out loud is hysterical 💀 Thoughts? 👇\n\n#TheBigBangTheory #AmyFarrahFowler #PennyHofstadter #SitcomVault #FunnyClips",
        "caption_p2": "When Sheldon finally finds out he is the protagonist in Amy's steamy time-travel romance novel 📖😭\n\nWould you read Amy's completed novel? Drop your answer 👇\n\n#TheBigBangTheory #MayimBialik #JimParsons #SitcomReels #ComedyMoments",
        "comment_p1": "Penny's dramatic reading voice deserves an Oscar 😂",
        "comment_p2": "'A time-traveling physicist with a lust for adventure' 💀"
    },
    {
        "ep": 21,
        "title_p1": "[Part 1/2] Sheldon's Hilarious Apology Tour Begins 🤣",
        "title_p2": "[Part 2/2] The Worst Apology In Sitcom History 💀",
        "caption_p1": "Sheldon is forced to apologize to everyone he insulted, but his apologies somehow end up insulting them even more 💀\n\nCan Sheldon Cooper ever give a genuine apology without a disclaimer? 😂 Let's settle this 👇\n\n#TheBigBangTheory #SheldonCooper #ApologyTour #SitcomVault #ComedyClips",
        "caption_p2": "Sheldon: 'I am sorry that you are incapable of grasping my genius.' Peak Cooper logic 😭\n\nWho in your life gives apologies just like Sheldon? Tag them! 👇\n\n#TheBigBangTheory #JimParsons #SitcomReels #FunnyMoments #Sitcoms",
        "comment_p1": "Only Sheldon could make an apology sound like a direct personal attack 😂",
        "comment_p2": "Leonard's blood pressure during this scene 📈💀"
    },
    {
        "ep": 22,
        "title_p1": "[Part 1/2] Leonard's Ultimate Moment Of Embarrassment 💀",
        "title_p2": "[Part 2/2] When Leonard Can't Escape The Roast 😭",
        "caption_p1": "Leonard gets caught in the most awkward situation imaginable in front of the whole university physics department 💀\n\nNobody suffers comedic embarrassment quite like Leonard Hofstadter 😂 Agree? 👇\n\n#TheBigBangTheory #LeonardHofstadter #SheldonCooper #SitcomVault #ComedyReels",
        "caption_p2": "The gang gathering around to analyze Leonard's failure like an experiment is peak friendship in TBBT 😭\n\nWhich character is the most savage roaster in the gang? Vote below 👇\n\n#TheBigBangTheory #HowardWolowitz #PennyHofstadter #SitcomReels #FunnyMoments",
        "comment_p1": "Leonard's facial expressions when he's defeated are legendary 💀",
        "comment_p2": "True friends never let you live down an embarrassing moment 😂"
    },
    {
        "ep": 23,
        "title_p1": "[Part 1/2] Beverly Roasts Leonard & Penny's Marriage 💀",
        "title_p2": "[Part 2/2] Beverly's Cold-Blooded Marriage Advice 😭",
        "caption_p1": "Beverly Hofstadter visits and immediately psychoanalyzes Leonard and Penny's relationship with zero mercy 💀\n\nIs Christine Baranski as Beverly Hofstadter the greatest guest star on TBBT? Vote below 👇\n\n#TheBigBangTheory #BeverlyHofstadter #LeonardAndPenny #SitcomVault #ComedyClips",
        "caption_p2": "Beverly: 'Penny sought a man she could manage, and Leonard sought a maternal surrogate.' 💀 Cold-blooded academic truth!\n\nPenny's reaction is iconic 😂 Drop a comment below! 👇\n\n#TheBigBangTheory #ChristineBaranski #KaleyCuoco #SitcomReels #FunnyMoments",
        "comment_p1": "Christine Baranski steals every single scene she appears in 👏",
        "comment_p2": "Beverly does not hold back for a single second 💀"
    },
    {
        "ep": 24,
        "title_p1": "[Part 1/2] Sheldon Loses The Professor Proton Role 😭",
        "title_p2": "[Part 2/2] Sheldon Confronts Professor Proton 💀",
        "caption_p1": "Sheldon auditions to be the new Professor Proton and completely loses his mind when things don't go according to plan 😭\n\nBob Newhart as Professor Proton brought out the funniest side of Sheldon Cooper ❤️ Thoughts? 👇\n\n#TheBigBangTheory #ProfessorProton #BobNewhart #SheldonCooper #SitcomVault",
        "caption_p2": "The deadpan delivery of Bob Newhart contrasting with Sheldon's hyperactive neurotic energy is television history 💀\n\nDrop a ❤️ for the legendary Bob Newhart! 👇\n\n#TheBigBangTheory #BobNewhart #JimParsons #SitcomReels #ComedyGold",
        "comment_p1": "Bob Newhart's deadpan sighs are comedy perfection 👏",
        "comment_p2": "Sheldon meeting his childhood hero will always be iconic ❤️"
    },
    {
        "ep": 25,
        "title_p1": "[Part 1/2] Sheldon Can't Hide His Extreme Jealousy 😂",
        "title_p2": "[Part 2/2] When Sheldon Loses Control 💀",
        "caption_p1": "Someone else gets academic recognition and Sheldon Cooper physically cannot stop his eye from twitching with jealousy 😭\n\nSheldon's ego vs reality is the greatest rivalry in sitcom history 😂 Agree? 👇\n\n#TheBigBangTheory #SheldonCooper #JealousSheldon #SitcomVault #ComedyClips",
        "caption_p2": "Sheldon trying to convince everyone that his work is 1000x more important will never not be funny 💀\n\nWhat's your all-time favorite Sheldon meltdown? Let us know below 👇\n\n#TheBigBangTheory #JimParsons #SitcomReels #FunnyMoments #Sitcoms",
        "comment_p1": "Sheldon's twitching eye when he's jealous is elite physical acting 😂",
        "comment_p2": "His ego could fill the entire university 💀"
    }
]


def build_batch_items():
    items = []
    for meta in EPISODES_METADATA:
        ep = meta["ep"]
        for part in (1, 2):
            matches = list(REELS_DIR.glob(f"diepvo8265_{ep:02d}_part{part}_*.mp4"))
            if not matches:
                print(f"[WARN] No file found for Ep {ep} Part {part}")
                continue
            video_file = matches[0]
            title = meta[f"title_p{part}"]
            caption = meta[f"caption_p{part}"]
            comment = meta[f"comment_p{part}"]

            items.append({
                "ep": ep,
                "part": part,
                "video_file": video_file,
                "filename": video_file.name,
                "title": title,
                "caption": caption,
                "comment": comment
            })
    return items


def main():
    items = build_batch_items()
    print(f"Loaded {len(items)} items for Batch 4.")

    # 1. Update Instagram Queue
    with open(IG_QUEUE_FILE, "r", encoding="utf-8") as f:
        ig_data = json.load(f)

    existing_ig_files = {x.get("file_name") for x in ig_data.get("queue", [])}
    cur_ig_idx = len(ig_data.get("queue", [])) + 1
    start_ig_date = datetime(2026, 11, 16, 19, 30)

    added_ig = 0
    for i, it in enumerate(items):
        fn = it["filename"]
        if fn in existing_ig_files:
            continue

        sched_dt = start_ig_date + timedelta(days=added_ig)
        sched_str = sched_dt.strftime("%Y-%m-%d %H:%M")

        entry = {
            "queue_index": cur_ig_idx,
            "id": f"diepvo8265_{it['ep']:02d}_p{it['part']}_{fn.replace('.mp4', '')}",
            "show": "The Big Bang Theory",
            "local_path": str(it["video_file"]).replace("\\", "/"),
            "file_name": fn,
            "title": it["title"],
            "caption": it["caption"],
            "status": "approved_for_publishing",
            "scheduled_for": sched_str,
            "instagram_media_id": None,
            "instagram_code": None,
            "instagram_url": None,
            "posted_at": None,
            "facebook_scheduled_for": (datetime(2026, 11, 16, 14, 0) + timedelta(days=added_ig)).strftime("%Y-%m-%d %H:%M"),
            "facebook_status": "pending",
            "youtube_title": it["title"].replace("[Part 1/2] ", "").replace("[Part 2/2] ", ""),
            "format_version": "v2",
            "hook_text": None,
            "first_comment": it["comment"],
            "trim_start": None,
            "trim_end": None,
            "duration": 70.0
        }
        ig_data["queue"].append(entry)
        existing_ig_files.add(fn)
        cur_ig_idx += 1
        added_ig += 1

    ig_data["total_items"] = len(ig_data["queue"])
    ig_data["pending_items"] = sum(1 for x in ig_data["queue"] if x.get("status") in ["pending", "approved_for_publishing"])
    ig_data["posted_items"] = sum(1 for x in ig_data["queue"] if x.get("status") == "posted")
    ig_data["last_updated"] = datetime.now().isoformat()

    with open(IG_QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(ig_data, f, indent=2, ensure_ascii=False)
    print(f"✅ Instagram Queue: Added {added_ig} items | Total: {ig_data['total_items']} | Pending: {ig_data['pending_items']}")

    # 2. Update Facebook Queue
    with open(FB_QUEUE_FILE, "r", encoding="utf-8") as f:
        fb_data = json.load(f)

    existing_fb_files = {x.get("file_name") for x in fb_data.get("queue", [])}
    cur_fb_idx = len(fb_data.get("queue", [])) + 1
    start_fb_date = datetime(2026, 11, 16, 14, 0)

    added_fb = 0
    for i, it in enumerate(items):
        fn = it["filename"]
        if fn in existing_fb_files:
            continue

        sched_dt = start_fb_date + timedelta(days=added_fb)
        sched_str = sched_dt.strftime("%Y-%m-%d %H:%M")

        fb_entry = {
            "queue_index": cur_fb_idx,
            "id": f"diepvo8265_{it['ep']:02d}_p{it['part']}_{fn.replace('.mp4', '')}",
            "show": "The Big Bang Theory",
            "local_path": str(it["video_file"]).replace("\\", "/"),
            "file_name": fn,
            "title": it["title"],
            "caption": it["caption"],
            "scheduled_for": sched_str,
            "facebook_scheduled_for": sched_str,
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 70.0
        }
        fb_data["queue"].append(fb_entry)
        existing_fb_files.add(fn)
        cur_fb_idx += 1
        added_fb += 1

    fb_data["total_items"] = len(fb_data["queue"])
    fb_data["pending_items"] = sum(1 for x in fb_data["queue"] if x.get("status") != "posted" and not x.get("facebook_video_id"))
    fb_data["posted_items"] = sum(1 for x in fb_data["queue"] if x.get("status") == "posted" or x.get("facebook_video_id"))

    with open(FB_QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(fb_data, f, indent=2, ensure_ascii=False)
    print(f"✅ Facebook Queue: Added {added_fb} items | Total: {fb_data['total_items']} | Pending: {fb_data['pending_items']}")


if __name__ == "__main__":
    main()
