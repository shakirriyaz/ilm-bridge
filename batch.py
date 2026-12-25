"""Usage: python batch.py <playlist-url> [model] [playlist-file] [initial-prompt]
Sequentially downloads audio and transcribes every lesson (Arabic) into lectures/<id>.ar.json.
Skips lessons already done, so it can be stopped and restarted. Writes lectures/playlist.json (order + titles)."""
import json, sys, pathlib, subprocess, glob, time, random
fails = 0
sys.stdout.reconfigure(encoding='utf-8')
from yt_dlp import YoutubeDL
from faster_whisper import WhisperModel

url = sys.argv[1]; model = sys.argv[2] if len(sys.argv) > 2 else 'large-v3-turbo'
plfile = sys.argv[3] if len(sys.argv) > 3 else 'playlist.json'
prompt = sys.argv[4] if len(sys.argv) > 4 else 'شرح العقيدة الواسطية للشيخ سليمان الرحيلي.'
L = pathlib.Path('lectures'); L.mkdir(exist_ok=True); pathlib.Path('audio').mkdir(exist_ok=True)

with YoutubeDL({'extract_flat': True, 'quiet': True}) as y:
    ents = y.extract_info(url, download=False)['entries']
pl = [{'n': k + 1, 'id': e['id'], 'title': e['title'], 'duration': e.get('duration')} for k, e in enumerate(ents)]
(L / plfile).write_text(json.dumps(pl, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(pl), 'lessons', flush=True)

from faster_whisper import BatchedInferencePipeline
m = WhisperModel(model, device='cpu', compute_type='int8', cpu_threads=8)
bp = BatchedInferencePipeline(model=m)
for p in pl:
    i = p['id']
    if (L / f'{i}.ar.json').exists(): continue
    if not glob.glob(f'audio/{i}.*'):
        time.sleep(random.uniform(20, 45))  # be gentle with YouTube
        for _ in range(3):  # CLI path works where the Python API gave 403
            subprocess.run([sys.executable, '-m', 'yt_dlp', '--js-runtimes', 'node', '-q', '--no-progress', '-f', 'bestaudio[ext=m4a]',
                            '-o', 'audio/%(id)s.%(ext)s', '--', i])
            if glob.glob(f'audio/{i}.*'): break
        else:
            fails += 1
            print(f'[{p["n"]}] download failed, skipping {i}', flush=True)
            if fails >= 3: print('3 downloads failed in a row (YouTube block?) - stopping; rerun later', flush=True); break
            continue
        fails = 0
    f = glob.glob(f'audio/{i}.*')[0]
    print(f'[{p["n"]}] transcribing {i}', flush=True)
    segs, info = m.transcribe(f, language='ar', vad_filter=True, beam_size=1, condition_on_previous_text=False,
                              initial_prompt=prompt)
    out = [{'s': round(s.start, 1), 'e': round(s.end, 1), 'ar': s.text.strip()} for s in segs]
    if not out or out[-1]['e'] < 0.85 * info.duration:  # sanity: transcript must cover the audio
        print(f'[{p["n"]}] INCOMPLETE ({out[-1]["e"] if out else 0}s of {info.duration:.0f}s), not saved', flush=True); continue
    (L / f'{i}.ar.json').write_text(json.dumps({'id': i, 'segments': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'[{p["n"]}] done: {len(out)} segments', flush=True)
    pathlib.Path(f).unlink()  # free disk space; the transcript is saved
