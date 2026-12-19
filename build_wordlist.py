"""Usage: python build_wordlist.py   -> prints stems by frequency across all lectures/*.ar.json (skips ones already in translations/glossary.txt)"""
import json, glob, sys, collections, pathlib
sys.stdout.reconfigure(encoding='utf-8')
from arabic_norm import stem, norm, words
cnt = collections.Counter(); ex = collections.defaultdict(collections.Counter)
for f in glob.glob('lectures/*.ar.json'):
    for s in json.load(open(f, encoding='utf-8'))['segments']:
        for w in words(s['ar']):
            st = stem(w); cnt[st] += 1; ex[st][norm(w)] += 1
done = set()
g = pathlib.Path('translations/glossary.txt')
if g.exists():
    done = {l.split('|')[0] for l in g.read_text(encoding='utf-8').splitlines() if '|' in l}
start, n = int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(sys.argv[2]) if len(sys.argv) > 2 else 300
todo = [(s, c) for s, c in cnt.most_common() if s not in done]
tot = sum(cnt.values())
print('tokens', tot, 'unique stems', len(cnt), 'remaining', len(todo))
cov = 0
for s, c in todo[start:start + n]:
    cov += c
    print(f"{s}|{c}|{','.join(list(ex[s])[:3])}")
print('coverage of this batch: %.1f%%' % (100 * cov / tot))
