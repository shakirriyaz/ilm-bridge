"""Usage: python transcribe.py <video-id> [model]   (audio must be in audio/<id>.*)
Runs Whisper on CPU and writes lectures/<id>.ar.json (same format as fetch_transcript.py)."""
import json, sys, glob, pathlib
sys.stdout.reconfigure(encoding="utf-8")
from faster_whisper import WhisperModel

i = sys.argv[1]; model = sys.argv[2] if len(sys.argv) > 2 else 'large-v3'
f = glob.glob(f'audio/{i}.*')[0]
m = WhisperModel(model, device='cpu', compute_type='int8')
segs, info = m.transcribe(f, language='ar', vad_filter=True, beam_size=5, condition_on_previous_text=False,
                          initial_prompt='محاضرة في العقيدة والفقه للشيخ سليمان الرحيلي.')
out = []
for s in segs:
    out.append({'s': round(s.start, 1), 'e': round(s.end, 1), 'ar': s.text.strip()})
    print(f'{s.start:7.1f}  {s.text.strip()}', flush=True)
pathlib.Path('lectures').mkdir(exist_ok=True)
pathlib.Path(f'lectures/{i}.ar.json').write_text(json.dumps({'id': i, 'segments': out}, ensure_ascii=False, indent=1), encoding='utf-8')
