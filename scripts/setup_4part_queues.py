import json
from pathlib import Path

def update_queues():
    fb_queue_path = Path("data/facebook_queue.json")
    with open(fb_queue_path, "r", encoding="utf-8") as f:
        fb_data = json.load(f)

    # Preserve posted items (1-4)
    posted_items = [it for it in fb_data.get("queue", []) if it.get("status") == "posted" or it.get("facebook_video_id")]

    four_part_items = [
        {
            "queue_index": 5,
            "id": "P0sJSTPRUBY_p1_4part_1",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/part_1_howard_hot_22s.mp4",
            "file_name": "part_1_howard_hot_22s.mp4",
            "title": "[Part 1/4] Howard thinks he is too hot 💀",
            "caption": "Howard really convinced himself he's the heartthrob of the physics department 💀 Bernadette was not having it for a single second!\n\nWho had the best roasts in the entire show: Bernadette or Penny? Drop your vote 👇\n\n#TheBigBangTheory #HowardWolowitz #BernadetteRostenkowski #SitcomVault #Sitcoms #Comedy",
            "scheduled_for": "2026-10-13 14:00",
            "facebook_scheduled_for": "2026-10-13 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 22.8
        },
        {
            "queue_index": 6,
            "id": "P0sJSTPRUBY_p1_4part_2",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/part_2_brown_bear_19s.mp4",
            "file_name": "part_2_brown_bear_19s.mp4",
            "title": "[Part 2/4] Sheldon's savage advice to Leonard 💀",
            "caption": "\"Leave Leonard in the woods like a wounded brown bear?!\" 😭 Sheldon's idea of emotional support and career counseling is absolutely unhinged 💀\n\nWould you ever trust career advice from Sheldon Cooper? Let's settle this in the comments 👇\n\n#TheBigBangTheory #SheldonCooper #LeonardHofstadter #SitcomVault #FunnyMoments #Sitcoms",
            "scheduled_for": "2026-10-14 14:00",
            "facebook_scheduled_for": "2026-10-14 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 19.5
        },
        {
            "queue_index": 7,
            "id": "P0sJSTPRUBY_p1_4part_3",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/part_3_amy_secret_9s.mp4",
            "file_name": "part_3_amy_secret_9s.mp4",
            "title": "[Part 3/4] Amy casually drops a secret 😳",
            "caption": "Wait... Amy has WHAT where?! 😳 Nobody saw that confession coming from Amy Farrah Fowler 💀\n\nThe writers dropped this random detail and never explained it again 😂 Did this shock you when you first heard it? 👇\n\n#TheBigBangTheory #AmyFarrahFowler #SheldonCooper #SitcomVault #Sitcoms #Comedy",
            "scheduled_for": "2026-10-15 14:00",
            "facebook_scheduled_for": "2026-10-15 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 9.0
        },
        {
            "queue_index": 8,
            "id": "P0sJSTPRUBY_p1_4part_4",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/part_4_sheldon_wine_21s.mp4",
            "file_name": "part_4_sheldon_wine_21s.mp4",
            "title": "[Part 4/4] Sheldon's scientific definition of wine 🍷🤣",
            "caption": "Penny tries offering Sheldon a glass of wine to unwind, but his science brain immediately ruins the vibe 🍷💀\n\nOnly Sheldon could turn relaxing with a drink into a chemistry lecture 😂 Would you drink wine after hearing this? 👇\n\n#TheBigBangTheory #SheldonCooper #PennyHofstadter #SitcomVault #FunnyMoments #Sitcoms",
            "scheduled_for": "2026-10-16 14:00",
            "facebook_scheduled_for": "2026-10-16 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 21.4
        },
        {
            "queue_index": 9,
            "id": "diepvo8265_06_p1_part1",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/reel_14_sheldon_flowers_pie_24s.mp4",
            "file_name": "reel_14_sheldon_flowers_pie_24s.mp4",
            "title": "[Part 1/4] Sheldon taking credit for Howard's gifts 😭",
            "caption": "Sheldon thinks 'the gift of knowledge' is plenty until he sees Howard with pie and flowers 💀\n\nWould you have handed over your gifts to Sheldon? 👇\n\n#TheBigBangTheory #SheldonCooper #HowardWolowitz #SitcomVault #FunnyMoments #Sitcoms",
            "scheduled_for": "2026-10-17 14:00",
            "facebook_scheduled_for": "2026-10-17 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 24.5
        },
        {
            "queue_index": 10,
            "id": "diepvo8265_06_p1_part2",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/reel_15_sheldon_surprise_visit_19s.mp4",
            "file_name": "reel_15_sheldon_surprise_visit_19s.mp4",
            "title": "[Part 2/4] Sheldon's traumatic surprise visit 😳",
            "caption": "Sheldon wanted to surprise his mother, but he was the one who got traumatized for life 😭\n\nDid you feel bad for Sheldon or Mary Cooper here? 👇\n\n#TheBigBangTheory #SheldonCooper #MaryCooper #SitcomVault #Sitcoms #Comedy",
            "scheduled_for": "2026-10-18 14:00",
            "facebook_scheduled_for": "2026-10-18 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 19.5
        },
        {
            "queue_index": 11,
            "id": "diepvo8265_06_p1_part3",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/reel_16_sheldon_good_time_charlie_20s.mp4",
            "file_name": "reel_16_sheldon_good_time_charlie_20s.mp4",
            "title": "[Part 3/4] Sheldon planning his confrontation 💀",
            "caption": "Sheldon insists on giving that 'good time Charlie the heave-ho' 😭\n\nDoes Sheldon have any right to interfere in his mom's dating life? 👇\n\n#TheBigBangTheory #SheldonCooper #MaryCooper #SitcomVault #FunnyMoments #Sitcoms",
            "scheduled_for": "2026-10-19 14:00",
            "facebook_scheduled_for": "2026-10-19 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 20.0
        },
        {
            "queue_index": 12,
            "id": "diepvo8265_06_p1_part4",
            "show": "The Big Bang Theory",
            "local_path": "D:/Projects/movie-shorts-pipeline/movie-shorts-pipeline/media_output/v2_samples/reel_17_sheldon_naked_sex_20s.mp4",
            "file_name": "reel_17_sheldon_naked_sex_20s.mp4",
            "title": "[Part 4/4] Sheldon confronts his mom with zero filter 💀",
            "caption": "Sheldon Cooper knocks on the door and immediately drops the most blunt statement ever 💀\n\nIs this the most awkward Sheldon moment in the entire show? 👇\n\n#TheBigBangTheory #SheldonCooper #MaryCooper #SitcomVault #Sitcoms #Comedy",
            "scheduled_for": "2026-10-20 14:00",
            "facebook_scheduled_for": "2026-10-20 14:00",
            "status": "approved_for_publishing",
            "facebook_status": "pending",
            "facebook_video_id": None,
            "facebook_url": None,
            "duration": 19.6
        }
    ]

    fb_data["queue"] = posted_items + four_part_items
    fb_data["total_items"] = len(fb_data["queue"])
    fb_data["posted_items"] = len(posted_items)
    fb_data["pending_items"] = len(four_part_items)

    with open(fb_queue_path, "w", encoding="utf-8") as f:
        json.dump(fb_data, f, indent=2, ensure_ascii=False)

    print(f"[OK] Updated Facebook Queue: {len(posted_items)} posted, {len(four_part_items)} pending 4-part items.")

    # Also update Instagram queue titles to clearly indicate [Part 3/4], [Part 4/4] and [Part 1/4] to [Part 4/4] for arc 2
    ig_queue_path = Path("data/instagram_queue.json")
    with open(ig_queue_path, "r", encoding="utf-8") as f:
        ig_data = json.load(f)

    for item in ig_data.get("queue", []):
        idx = item.get("queue_index")
        if idx == 12:
            item["title"] = "[Part 3/4] Amy casually drops a secret 😳"
        elif idx == 13:
            item["title"] = "[Part 4/4] Sheldon's scientific definition of wine 🍷🤣"
        elif idx == 14:
            item["title"] = "[Part 1/4] Sheldon taking credit for Howard's gifts 😭"
        elif idx == 15:
            item["title"] = "[Part 2/4] Sheldon's traumatic surprise visit 😳"
        elif idx == 16:
            item["title"] = "[Part 3/4] Sheldon planning his confrontation 💀"
        elif idx == 17:
            item["title"] = "[Part 4/4] Sheldon confronts his mom with zero filter 💀"

    with open(ig_queue_path, "w", encoding="utf-8") as f:
        json.dump(ig_data, f, indent=2, ensure_ascii=False)

    print(f"[OK] Updated Instagram Queue titles for Part 3 & Part 4, and Series 2 Parts 1-4.")

if __name__ == "__main__":
    update_queues()
