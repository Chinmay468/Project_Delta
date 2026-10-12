import yt_dlp
import json

queries = [
    "helenemoo shorts",
    "norway cabin view shorts",
    "lofoten hiking pov shorts",
    "switzerland flower meadow 4k shorts",
    "lake blausee walking shorts",
    "alex kassner shorts",
    "norway fjord boat pov shorts",
    "switzerland walking path shorts"
]

ydl_opts = {
    'quiet': True,
    'extract_flat': True,
    'default_search': 'ytsearch6'
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    for q in queries:
        try:
            res = ydl.extract_info(q, download=False)
            entries = res.get('entries', [])
            print(f"=== Query: {q} ({len(entries)} results) ===")
            for e in entries:
                if e:
                    vid_id = e.get('id')
                    dur = e.get('duration')
                    uploader = e.get('uploader')
                    title = (e.get('title') or '').encode('ascii', 'replace').decode('ascii')
                    print(f"{vid_id} | {dur}s | {uploader} | {title}")
        except Exception as ex:
            print(f"Error {q}: {ex}")
