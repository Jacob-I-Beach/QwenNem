"""Local development selector. Only title and slug metadata, with no network."""
import html
import re
import unicodedata
from urllib.parse import unquote, urlsplit


def terms(text):
    normal = unicodedata.normalize('NFKC', html.unescape(text)).casefold()
    return tuple(re.findall(r'[^\W_]+', normal))


def ranked(items, target, host, kind, limit=3):
    # Search a licensed/authorized collection provided locally by the caller.
    # Exact digits matter. One number in the wrong slot is a different mission.
    phrase = terms(target)
    if not phrase or not host or len(phrase)>18 or not 1 <= limit <= 10:
        return []
    out = {}
    for i, row in enumerate(items):
        if i >= 5000:
            break
        raw = row.get('url')
        if not isinstance(raw,str) or len(raw)>1000 or any(ch.isspace() for ch in raw):
            continue
        try:
            url = urlsplit(raw)
            if (url.scheme != 'https' or url.hostname != host or url.port is not None
                or url.username is not None or url.netloc != host or url.query or url.fragment):
                continue
        except ValueError:
            continue
        # No controls, user-supplied paths, network access or redirect following.
        path = unquote(url.path).rstrip('/')
        if '\\' in path or '..' in path.split('/') or any(not ch.isprintable() for ch in path):
            continue
        label = str(row.get('title',''))[:384]
        leaf = terms(path.rsplit('/',1)[-1])
        hit = terms(label) == phrase and bool(label)
        if not hit and leaf != phrase:
            continue
        if kind and row.get('kind') != kind:
            continue
        score = 2 * int(hit) + int(leaf == phrase)
        out[raw] = max(score, out.get(raw,0))
    # A single returned URL remains a proposed lead. It cannot certify the fact.
    return sorted(out, key=lambda raw:(-out[raw], raw))[:limit]
