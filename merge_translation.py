"""Usage: python merge_translation.py <id> "<title>" <part-files...>
Part files: one English line per Arabic segment, optionally prefixed 'N|' (checked against the segment index).
Writes lectures/<id>.json and updates lectures/index.json."""
import json, sys, pathlib, re
i, title, *parts = sys.argv[1:]
ar = json.loads(pathlib.Path(f'lectures/{i}.ar.json').read_text(encoding='utf-8'))['segments']
en = []
for p in parts:
    for l in pathlib.Path(p).read_text(encoding='utf-8').splitlines():
        if not l.strip(): continue
        m = re.match(r'^(\d+)\|(.*)$', l)
        if m:
            assert int(m.group(1)) == len(en), f'{p}: line numbered {m.group(1)} but expected {len(en)}'
            l = m.group(2)
        en.append(l.strip())
assert len(en) == len(ar), f'{len(en)} English lines vs {len(ar)} Arabic segments'
for a, e in zip(ar, en): a['en'] = e
pathlib.Path(f'lectures/{i}.json').write_text(json.dumps({'id': i, 'title': title, 'segments': ar}, ensure_ascii=False, indent=1), encoding='utf-8')
ip = pathlib.Path('lectures/index.json'); idx = [x for x in json.loads(ip.read_text(encoding='utf-8')) if x['id'] != i]
idx.append({'id': i, 'title': title}); ip.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding='utf-8')
print('ok', len(ar))
