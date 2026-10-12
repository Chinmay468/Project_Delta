import yt_dlp

def inspect_channel(handle, max_entries=25):
    url = f"https://www.youtube.com/{handle}/shorts"
    ydl_opts = {'extract_flat': True, 'quiet': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            res = ydl.extract_info(url, download=False)
            entries = res.get('entries', [])
            print(f"=== {handle} ({len(entries)} shorts) ===")
            for idx, e in enumerate(entries[:max_entries], 1):
                if e:
                    vid = e.get('id')
                    title = (e.get('title') or '').encode('ascii', 'replace').decode('ascii')
                    dur = e.get('duration')
                    print(f"{idx}. {vid} | {dur}s | {title}")
    except Exception as ex:
        print(f"Error {handle}: {ex}")

inspect_channel('@visitnorway', 25)
print("--------------------------------------------------")
inspect_channel('@asasteinars', 25)
