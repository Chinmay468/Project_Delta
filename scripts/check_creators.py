import yt_dlp

creators = [
    '@helenemoo',
    '@sennarelax',
    '@michelphotography_ch',
    '@giuliogroebert',
    '@karl_shakur',
    '@visitnorway',
    '@themodernlepper',
    '@asasteinars',
    '@elias_karlsson',
    '@fabian.huebner'
]

ydl_opts = {'extract_flat': True, 'quiet': True}
for handle in creators:
    url = f"https://www.youtube.com/{handle}/shorts"
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            res = ydl.extract_info(url, download=False)
            entries = res.get('entries', [])
            print(f"SUCCESS: {handle} has {len(entries)} shorts")
            for e in entries[:3]:
                if e:
                    t = (e.get('title') or '').encode('ascii', 'replace').decode('ascii')
                    print(f"   {e.get('id')} | {t}")
    except Exception as e:
        print(f"FAIL: {handle} -> {e}")
