from pathlib import Path

p = Path("scripts/youtube_cloud_publisher.py")
text = p.read_text(encoding="utf-8")
old = '"local_media_dirs": [Path(r"D:\\Media\\shorts\\optimized"), Path(r"D:\\Media\\shorts\\diepvo8265_reels"), Path(r"D:\\Media\\shorts\\himym")]'
new = '"local_media_dirs": [ROOT / "cloud_upload_3weeks_sitcom", ROOT / "cloud_upload_4parts", ROOT / "cloud_upload_batch3_james_earl_jones", Path(r"D:\\Media\\shorts\\optimized"), Path(r"D:\\Media\\shorts\\diepvo8265_reels"), Path(r"D:\\Media\\shorts\\himym")]'
if old in text:
    p.write_text(text.replace(old, new), encoding="utf-8")
    print("Added cloud_upload dirs to local_media_dirs")
else:
    print("Old pattern not found in youtube_cloud_publisher.py")
