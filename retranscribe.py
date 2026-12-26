"""Usage: python retranscribe.py <id> [<id> ...]
Re-transcribes lessons with the slower, more accurate large-v3 (non-turbo) model, sequentially (no batching),
then swaps the result in only if it covers the audio. The old transcript is kept in lectures_old/."""
import json, sys, pathlib, subprocess, glob, shutil
sys.stdout.reconfigure(encoding='utf-8')
from faster_whisper import WhisperModel
L = pathlib.Path('lectures'); O = pathlib.Path('lectures_old'); O.mkdir(exist_ok=True); pathlib.Path('audio').mkdir(exist_ok=True)
prompt = 'شرح كتاب التوحيد للشيخ صالح بن عبد العزيز سندي.'
m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4)
for i in sys.argv[1:]:
    if not glob.glob(f'audio/{i}.*'):
        for _ in range(3):
            subprocess.run([sys.executable, '-m', 'yt_dlp', '--js-runtimes', 'node', '-q', '--no-progress', '-f', 'bestaudio[ext=m4a]',
                            '-o', 'audio/%(id)s.%(ext)s', '--', i])
            if glob.glob(f'audio/{i}.*'): break
    fs = glob.glob(f'audio/{i}.*')
    if not fs: print(f'{i}: download failed', flush=True); continue
    print(f'{i}: transcribing with large-v3', flush=True)
    segs, info = m.transcribe(fs[0], language='ar', vad_filter=True, beam_size=2, condition_on_previous_text=False, initial_prompt=prompt)
    out = []
    for s in segs:
        out.append({'s': round(s.start, 1), 'e': round(s.end, 1), 'ar': s.text.strip()})
        if len(out) % 100 == 0: print(f'{i}: {len(out)} segs, at {s.end/60:.0f} of {info.duration/60:.0f} min', flush=True)
    if not out or out[-1]['e'] < 0.85 * info.duration or len(out) < info.duration / 12:
        print(f'{i}: INCOMPLETE/too sparse ({len(out)} segs, {out[-1]["e"] if out else 0:.0f}s of {info.duration:.0f}s), not swapped', flush=True)
        (L / f'{i}.retry.json').write_text(json.dumps({'id': i, 'segments': out}, ensure_ascii=False, indent=1), encoding='utf-8'); continue
    old = L / f'{i}.ar.json'
    if old.exists(): shutil.move(str(old), str(O / f'{i}.ar.json'))
    old.write_text(json.dumps({'id': i, 'segments': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{i}: done, {len(out)} segments (replaced)', flush=True)
    pathlib.Path(fs[0]).unlink()
