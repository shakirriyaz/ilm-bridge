"""Usage: python fetch_transcript.py <youtube-url-or-id> [more...]
Writes lectures/<id>.ar.json with Arabic segments (merged to ~8-20s chunks),
ready to be translated into lectures/<id>.json."""
import json, re, sys, pathlib
from youtube_transcript_api import YouTubeTranscriptApi

def vid(u):
    m = re.search(r'(?:v=|youtu\.be/|embed/|live/)([\w-]{11})', u)
    return m.group(1) if m else u

def get(id_):
    api = YouTubeTranscriptApi()
    tl = api.list(id_)
    try: t = tl.find_transcript(['ar'])
    except Exception: t = next(iter(tl))
    print(f'  using {t.language_code} ({"auto" if t.is_generated else "manual"})')
    return [{'s': x.start, 'd': x.duration, 't': x.text.replace('\n', ' ').strip()} for x in t.fetch()]

def merge(raw, min_len=8, max_len=20):
    out, cur = [], None
    for r in raw:
        if not r['t']: continue
        if cur is None: cur = {'s': round(r['s'], 1), 'e': r['s'] + r['d'], 'ar': r['t']}
        else: cur['ar'] += ' ' + r['t']; cur['e'] = r['s'] + r['d']
        if cur['e'] - cur['s'] >= min_len and (re.search(r'[.؟!،,]$', cur['ar']) or cur['e'] - cur['s'] >= max_len):
            out.append(cur); cur = None
    if cur: out.append(cur)
    for o in out: o['e'] = round(o['e'], 1)
    return out

if __name__ == '__main__':
    pathlib.Path('lectures').mkdir(exist_ok=True)
    for u in sys.argv[1:]:
        i = vid(u); print(i)
        try:
            segs = merge(get(i))
        except Exception as e:
            print('  no captions available:', type(e).__name__); continue
        pathlib.Path(f'lectures/{i}.ar.json').write_text(json.dumps({'id': i, 'segments': segs}, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'  {len(segs)} segments, ends at {segs[-1]["e"]:.0f}s')
