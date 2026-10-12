import os
from faster_whisper import WhisperModel

model = WhisperModel('base', device='cpu', compute_type='int8')
files = [
    'scratch/diverse_candidates_2/swiss_countryside_stroll_Lg8x-1y8KwI.mp4',
    'scratch/diverse_candidates/giulio_stone_bridge_verzasca_4ZJylR66jj4.mp4',
    'scratch/diverse_candidates/giulio_hiking_trail_pov_wuEdQuw3K60.mp4',
    'scratch/diverse_candidates/ronald_silent_mirror_lake_rVKYA9ytOb8.mp4',
    'scratch/diverse_candidates/giulio_scenic_train_window_qimCOCWtbCw.mp4',
    'scratch/diverse_candidates/giulio_lake_lucerne_bench_44OQf7-2gBA.mp4'
]

print('=== AUDIO CHECK ===')
for f in files:
    if os.path.exists(f):
        segments, info = model.transcribe(f, vad_filter=True)
        seg_list = list(segments)
        text = ' '.join([s.text for s in seg_list]).strip()
        print(f"{os.path.basename(f)}: speech_segments={len(seg_list)}, text='{text}', prob={info.language_probability:.2f}")
    else:
        print(f"File not found: {f}")
