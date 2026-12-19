"""Arabic normalisation + light stemming. MUST stay in sync with stem() in index.html."""
import re
TASHKEEL = re.compile('[ً-ٰٟـ]')
PUNCT = re.compile(r'[^ء-ي]')

def norm(w):
    w = TASHKEEL.sub('', w)
    w = re.sub('[أإآٱ]', 'ا', w)
    w = w.replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي').replace('ة', 'ه')
    return PUNCT.sub('', w)

PREFIXES = ['وال', 'فال', 'بال', 'كال', 'لل', 'ال', 'ول', 'فل', 'وب', 'فب', 'وك', 'و', 'ف', 'ب', 'ل', 'ك']
SUFFIXES = ['ونه', 'ونها', 'ها', 'هم', 'هن', 'كم', 'نا', 'ون', 'ين', 'ان', 'ات', 'ني', 'ه', 'ك', 'ي']

def stem(w):
    w = norm(w)
    if len(w) <= 3: return w
    for p in PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]; break
    for s in sorted(SUFFIXES, key=len, reverse=True):
        if w.endswith(s) and len(w) - len(s) >= 3:
            w = w[:-len(s)]; break
    return w

def words(text):
    return [x for x in re.split(r'\s+', text) if norm(x)]
