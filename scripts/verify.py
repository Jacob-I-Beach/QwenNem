"""Audit the published record offline using only the Python standard library."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs'


def ensure(value, message):
    if not value:
        raise RuntimeError(message)


class Catalog(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.studies = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'article':
            self.studies += 1
        if tag == 'a':
            self.links.append(dict(attrs)['href'])


def check_link(origin, href):
    link = urlsplit(href)
    if link.scheme in ('http', 'https', 'mailto') or not link.path:
        return
    target = (origin.parent / unquote(link.path)).resolve()
    ensure(target.is_relative_to(ROOT) and target.exists(),
           f'Missing or external local target in {origin.name} — {href}')


STUDIES = [
    ('Qwen4-program', 'verify20.py'),
    ('Qwen4-phase-two', 'verify21.py'),
    ('Qwen4-evidence-policy', 'verify22.py'),
    ('Qwen4-live-assessment', 'verify24.py'),
    ('Qwen4-selective-assessment', 'verify25.py'),
    ('Qwen4-student-r2', 'verify26.py'),
    ('Qwen4-student-r3', 'verify27.py'),
    ('Qwen4-student-r4', 'verify28.py'),
    ('Qwen4-integrated', 'verify29.py'),
    ('Qwen4-sampling', 'verify30.py'),
    ('Qwen4-web-research', 'verify31.py'),
    ('studio-engine-kit', 'verify.py'),
    ('studio-engine-kit/live', 'verify.py'),
    ('studio-engine-kit/actions', 'verify.py'),
    ('studio-engine-kit/availability', 'verify.py'),
    ('studio-engine-kit/computer', 'verify.py'),
    ('studio-engine-kit/chat-control', 'verify.py'),
    ('studio-engine-kit/media-return', 'verify.py'),
    ('studio-engine-kit/browser-view', 'verify.py'),
    ('studio-engine-kit/task-control', 'verify.py'),
    ('studio-engine-kit/cross-app', 'verify.py'),
    ('studio-engine-kit/d0', 'verify.py'),
    ('studio-engine-kit/d1', 'verify.py'),
    ('studio-engine-kit/d2', 'verify.py'),
    ('studio-engine-kit/d3', 'validate.py'),
    ('studio-engine-kit/agent-research', 'validate.py'),
    ('studio-engine-kit/inkling', 'validate.py'),
    ('studio-engine-kit/lean-opening', 'validate.py'),
    ('studio-engine-kit/research-recovery', 'validate.py'),
    ('studio-engine-kit/portable-profiles', 'validate.py'),
    ('studio-engine-kit/runtime', 'validate.py'),
    ('studio-engine-kit/runtime-phase1', 'validate.py'),
    ('studio-engine-kit/runtime-phase2', 'validate.py'),
    ('studio-engine-kit/runtime-phase3', 'validate.py'),
    ('studio-engine-kit/runtime-phase4', 'validate.py'),
    ('studio-engine-kit/runtime-phase5', 'validate.py'),
    ('studio-engine-kit/runtime-phase6', 'validate.py'),
    ('asterwick', 'validate.py'),
    ('asterwick/7ab', 'validate.py'),
    ('asterwick/7bc', 'validate.py'),
    ('asterwick/7b1', 'validate.py'),
    ('asterwick/7b2', 'validate.py'),
    ('asterwick/7c', 'validate.py'),
    ('asterwick/7d1', 'validate.py'),
    ('asterwick/7d', 'validate.py'),
]


def catalog_check():
    catalog = Catalog()
    catalog.feed((ROOT / 'OPEN.html').read_text(encoding='utf-8'))
    for href in catalog.links:
        check_link(ROOT / 'OPEN.html', href)
    index = (ROOT / 'docs/studies.md').read_text(encoding='utf-8')
    studies = set(re.findall(r'\]\(\.\./outputs/([^/()\s]+)/', index))
    linked = {url.split('/')[1] for url in catalog.links
              if url.startswith('outputs/') and url.count('/') >= 2}
    ensure(studies == linked and len(studies) == catalog.studies == 56,
           'Study index is incomplete.')
    roadmap = (OUT / 'local-AI-master-roadmap.md').read_text(encoding='utf-8-sig')
    ids = [int(t) for t in re.findall(r'(?m)^- \*\*(\d{2,3})\. ', roadmap)]
    ensure(len(ids) >= 125 and ids == list(range(1, len(ids)+1)), 'Check roadmap numbering.')
    print(f'{catalog.studies} study areas, {len(catalog.links)} local catalog links, {len(ids)} research items', flush=True)


def markdown_check():
    """Check local inline destinations, excluding untracked private working paths."""
    docs = list(ROOT.glob("*.md")) + list((ROOT / "docs").rglob("*.md"))
    docs += list(OUT.rglob("*.md"))
    docs += list((ROOT / "work").rglob("*.md"))
    errors = []
    for doc in sorted(docs):
        for link in re.findall(r'\]\(([^)\n]+)\)', doc.read_text(encoding='utf-8-sig')):
            try:
                check_link(doc, link)
            except RuntimeError:
                errors.append(f"{doc.relative_to(ROOT)} -> {link}")
    ensure(not errors, "Broken Markdown links\n" + "\n".join(errors))
    print(f"Local link check in {len(docs)} Markdown files", flush=True)


def outcome_check():
    # Prevent the summary from silently diverging from the recorded runs.
    study = OUT / 'Qwen4-evidence-policy'
    read = lambda name: json.loads((study / name).read_bytes())
    result = read('results.json')
    for label, count in [('H', 13), ('D', 12), ('S', 12)]:
        rows = [x for x in result['rows'].values() if x['letter'] == label]
        ensure(len(rows) == 18 and sum(x['delivered'] for x in rows) == count,
               f'Reviewed deliveries changed for {label}.')
    decisions = read('resolution/review.json')['rows']
    ensure(sum(t['delivered'] for t in decisions.values()) == 13, 'Resolution score mismatch.')


def command(path, *args):
    subprocess.run([sys.executable, '-I', '-B', '-S', '-X', 'utf8', str(path), *args],
                   cwd=path.parent, check=True, timeout=180)


def checks():
    yield "catalog", catalog_check
    yield "Markdown", markdown_check
    for area, script in STUDIES:
        yield area, lambda path=OUT / area / script: command(path)
    yield "teacher inspection", lambda: command(ROOT / "work/qop24/inspect_teacher.py", "--test")
    yield "interruption self-test", lambda: command(OUT / "studio-engine-kit/runtime-phase6/interrupt.py")
    yield "portability controls", lambda: command(ROOT / "scripts/test_portability.py")
    yield "outcome totals", outcome_check


def run_all(items):
    failures = []
    passed = 0
    for name, check in items:
        print(f"\n{name}", flush=True)
        try:
            check()
        except Exception as error:
            print(f"FAILED {name} — {type(error).__name__} {error}", file=sys.stderr, flush=True)
            failures.append(name)
        else:
            passed += 1
    print(f"\n{passed}/{passed+len(failures)} checks passed.", flush=True)
    if failures:
        raise SystemExit("Failed checks — " + ", ".join(failures))


def main():
    ensure(sys.version_info >= (3, 11), 'Use Python 3.11 or newer.')
    ensure(__debug__, 'Run without Python optimization.')
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding="utf-8")
    print(f"Python {sys.version.split()[0]} on {sys.platform} · {len(STUDIES)} study verifiers", flush=True)
    run_all(checks())
    print('Released checks passed. The private teaching history is outside this checkout.')


if __name__ == '__main__':
    main()
