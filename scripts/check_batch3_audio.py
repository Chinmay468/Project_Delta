import glob, os
from faster_whisper import WhisperModel

model = WhisperModel('base', device='cpu', compute_type='int8')
files = sorted(glob.glob('scratch/alex_test/*.mp4'))
print('=== AUDIO CHECK BATCH 3 ===')
for f in files:
    segments, info = model.transcribe(f, vad_filter=True)
    seg_list = list(segments)
    text = ' '.join([s.text for s in seg_list]).strip()
    print(f"{os.path.basename(f)}: speech_segments={len(seg_list)}, text='{text}'")
