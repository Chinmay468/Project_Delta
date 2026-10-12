import os, shutil, json, subprocess
from pathlib import Path

dest_dir = Path(r"D:\Media\shorts\justnature_diverse_perspectives")
dest_dir.mkdir(parents=True, exist_ok=True)
art_dir = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb")

reels = [
    {
        'id': '01_verzasca_roman_stone_bridge_walk',
        'src': 'scratch/diverse_candidates/giulio_stone_bridge_verzasca_4ZJylR66jj4.mp4',
        'title': 'The Historic Roman Bridge of Valle Verzasca',
        'perspective': 'Ground Eye-Level / Bridge Crossing',
        'location': 'Ponte dei Salti, Lavertezzo, Switzerland 🇨🇭',
        'creator': '@giuliogroebert',
        'vibe': 'Eye-level view from the grassy embankment of the 17th-century double-arch stone bridge, crystalline emerald river flowing below, and autumn mountain foliage.',
        'audio': 'Peaceful ambient instrumental (0 human voice, 100% serene)',
        'caption': '''Walking into a living fairytale in Valle Verzasca 🇨🇭🍂 Where centuries-old stone bridges cross crystalline emerald waters.

📍 Ponte dei Salti, Lavertezzo, Switzerland
🎥 Video by: @giuliogroebert

Take a moment to breathe in the stillness. 🌿
Follow @justnature46 for daily serene escapes. ✨

#valleverzasca #switzerlandwonderland #inlovewithswitzerland #myswitzerland #swissalps #fairytalestravel #earthfocus #peacefulmoments #naturelovers''',
        'ss': '00:00:03'
    },
    {
        'id': '02_alpine_cliffside_hiking_trail_pov',
        'src': 'scratch/diverse_candidates/giulio_hiking_trail_pov_wuEdQuw3K60.mp4',
        'title': 'The Narrow Mountain Path Carved in Rock',
        'perspective': 'Hiking Trail POV / Footpath',
        'location': 'Dolomites / Italian Alps 🏔️',
        'creator': '@giuliogroebert',
        'vibe': 'Human-scale perspective walking along a dramatic mountain footpath cut into sheer limestone rock, autumn trees clinging to the ledge, and endless mountain peaks ahead.',
        'audio': 'Gentle ambient guitar & atmospheric pads (0 human voice, 100% serene)',
        'caption': '''Walking along the edge of the world... 🏔️🍂 When the trail gets narrow and the only sound is the mountain breeze.

📍 Alpine Cliff Trail
🎥 Video by: @giuliogroebert

Would you walk this trail? ✨
Follow @justnature46 for your daily mountain inspiration. 🌿

#hikingadventures #mountaintrail #dolomites #alps #trailwalk #roamtheplanet #stayandwander #hikingvibes #earthpix #peacefulplaces''',
        'ss': '00:00:03'
    },
    {
        'id': '03_fairytale_stone_village_gentle_rain',
        'src': 'scratch/alex_test/giulio_rainy_village_vibes.mp4',
        'title': 'Quiet Rain Falling on Historic Alpine Cottages',
        'perspective': 'Village Walking / Stepping Stones POV',
        'location': 'Corippo, Ticino, Switzerland 🇨🇭',
        'creator': '@giuliogroebert',
        'vibe': 'Ground-level stroll down mossy stone steps between historic slate-roof stone cottages, mist rolling down the mountain slopes, and golden autumn leaves.',
        'audio': 'Calm rainfall and soft acoustic strings (0 human voice, 100% serene)',
        'caption': '''There is something magical about quiet rainy days in an alpine village 🌧️🍂 Slate stone cottages, mossy steps, and golden mountain mist.

📍 Corippo, Ticino, Switzerland
🎥 Video by: @giuliogroebert

Save this for when you need a cozy, peaceful moment. 🕯️
Follow @justnature46 🌿

#ticino #switzerland #rainydayvibes #cozyvillage #slowliving #autumnvibes #earthfocus #peacefulnature #visualambassadors''',
        'ss': '00:00:02'
    },
    {
        'id': '04_silent_lakeside_driftwood_mirror',
        'src': 'scratch/diverse_candidates/ronald_silent_mirror_lake_rVKYA9ytOb8.mp4',
        'title': 'Dawn Silence on the Lake Shore',
        'perspective': 'Ultra-Low Ground / Shoreline Perspective',
        'location': 'Nordic / Alpine Mirror Lake 🌲',
        'creator': '@ronald_soethje',
        'vibe': 'Camera sitting directly on the mossy lakeshore behind an ancient twisted driftwood root, gazing across glassy, undisturbed water reflecting mountains in pastel morning light.',
        'audio': 'Soothing ambient cosmos tone (0 human voice, 100% serene)',
        'caption': '''Some mornings feel almost unreal... 🌅🌿 The lake was completely silent, the mountains mirrored perfectly in the still water.

🎥 Video by: @ronald_soethje

Pause. Breathe. Enjoy the stillness. ✨
Follow @justnature46 for daily moments of calm. 🌿

#mirrorlake #peacefulnature #morningcalm #naturephotography #reflectiongram #mindfulness #earthpix #discoverearth #serenity''',
        'ss': '00:00:03'
    },
    {
        'id': '05_panoramic_train_window_deep_snow',
        'src': 'scratch/diverse_candidates/giulio_scenic_train_window_qimCOCWtbCw.mp4',
        'title': 'Gliding Through Untouched Winter Pines',
        'perspective': 'Scenic Train Window POV',
        'location': 'Graubünden / Swiss Alps 🇨🇭❄️',
        'creator': '@giuliogroebert',
        'vibe': 'Looking out along the side of a red Swiss mountain train as it glides silently through deep, pristine powder snow and heavy snow-laden pine forests.',
        'audio': 'Ethereal ambient winter melody (0 human voice, 100% serene)',
        'caption': '''A winter wonderland from the train window... 🚂❄️ Gliding through untouched snow and quiet pine forests in the Swiss Alps.

📍 Swiss Alpine Railway, Switzerland
🎥 Video by: @giuliogroebert

Tag someone you would take this train journey with! 🤍
Follow @justnature46 for more peaceful escapes. 🌿

#swisstrains #winterwonderland #switzerlandtravel #rhb #glacierexpress #snowymountains #trainwindow #peacefulplaces #scenicjourney''',
        'ss': '00:00:02'
    }
]

manifest = []
for item in reels:
    src_file = Path(item['src'])
    out_video = dest_dir / f"{item['id']}.mp4"
    out_thumb = dest_dir / f"{item['id']}_thumb.jpg"
    art_thumb = art_dir / f"{item['id']}_thumb.jpg"
    
    shutil.copy2(src_file, out_video)
    
    subprocess.run(['ffmpeg', '-y', '-ss', item['ss'], '-i', str(out_video), '-vframes', '1', '-q:v', '2', str(out_thumb)], capture_output=True)
    shutil.copy2(out_thumb, art_thumb)
    
    item_info = dict(item)
    item_info['video_path'] = str(out_video)
    item_info['thumb_path'] = str(out_thumb)
    item_info['size_mb'] = round(out_video.stat().st_size / (1024*1024), 2)
    manifest.append(item_info)
    print(f"Packaged {item['id']}: {item_info['size_mb']} MB")

manifest_file = dest_dir / 'reels_manifest.json'
with open(manifest_file, 'w', encoding='utf-8') as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print('All 5 Diverse Perspective Reels packaged successfully!')
