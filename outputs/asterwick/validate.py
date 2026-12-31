"""Grade the saved experiments and the evidence index. Offline standard library."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import BASE, scores, check, read
from audit import audit

OUT=BASE.parent
ROOT=OUT.parent
SECTION=r'(<script type="application/json" id="archive">)(.*?)(</script>)'


def local_file(origin, link):
    target=urlsplit(link)
    if target.scheme=='https':
        return
    check(not target.scheme and not target.netloc,'unsupported link')
    p=(origin.parent/unquote(target.path)).resolve()
    check(p.is_relative_to(ROOT) and p.exists(),f'{origin.name} missing {link}')


def registry(records):
    check(len({r['id']for r in records})==len(records)==58,'register length')
    check(Counter(r['status'] for r in records)=={
        'Kept':11,'Capacity':2,'Engineering':5,'Conditional':10,'Interaction':8,
        'Open':16,'Regressed':3,'Rejected':3},'check dispositions against the decision summary')
    check(Counter(r['track']for r in records)=={'Runtime':17,'Model':13,'Agent':20,'Representation':8},'branches')
    for r in records:
        check(re.fullmatch('[QAMR][0-9]{2}',r['id'])and r['phase'] in ('7A','7B','7C','7D','7E','D4'),'id')
        check(r['trigger'] and r['comparison'] and r['finding'] and r['evidence'],'incomplete decision')
        for link in r['evidence']:
            check(re.fullmatch(r'[\w./-]+',link) and '..' not in link and not link.startswith('/'),'unsafe reference')
            target=(OUT/link).resolve()
            check(target.is_relative_to(OUT) and target.is_file(),r['id']+' missing '+link)
    all_sources={k for r in records for k in r['evidence']}
    studio={p.name for p in OUT.glob('studio-*.md')}
    check(len(studio)>=37 and studio.issubset(all_sources),'missing original Studio study')
    directory=ROOT/'docs/studies.md'
    if directory.exists():
        areas=set(re.findall(r'\]\(\.\./outputs/([^/()\s]+)/',directory.read_text('utf8')))
        check(len(areas)==56 and areas.issubset({p.split('/')[0] for p in all_sources}),'unlinked area')
    roadmap=(OUT/'local-AI-master-roadmap.md').read_text(encoding='utf-8-sig')
    nums=[int(k)for k in re.findall(r'(?m)^- \*\*(\d{2,3})\. ',roadmap)]
    check(nums[:154]==list(range(1,155)), 'roadmap order')
    assigned={n for r in records for n in r['items']}
    check(set(range(1,132))<=assigned<=set(nums),'review coverage')
    for f in [*BASE.glob('*.md'),OUT/'asterwick-phase7.md']:
        for link in re.findall(r'\]\(([^)\n]+)\)',f.read_text('utf8')):
            local_file(f,link)
    refs=re.findall(r'https://arxiv.org/abs/([\d.]+v\d+)',(BASE/'representations.md').read_text('utf8'))
    check(len(set(refs))==25,'literature count')
    return len(all_sources)


def viewer(pack,refresh=False):
    f=BASE/'index.html'
    page=f.read_text(encoding='utf8')
    matches=list(re.finditer(SECTION,page,re.S))
    check(len(matches)==1,'embedded archive')
    saved=matches[0]
    if refresh:
        encoded=json.dumps(pack,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
        page=page[:saved.start(2)]+encoded+page[saved.end(2):]
        f.write_bytes(page.encode())
    match=re.search(SECTION,page,re.S)
    check(match is not None and json.loads(match.group(2))==pack,'stale archives')
    check("default-src 'none'"in page and all(tok not in page for tok in
          ['fetch(','WebSocket(','XMLHttpRequest','src="https://','__DATA__']),'offline resource')
    for link in re.findall(r'href="([^"]+)"',page):
        if "'+"not in link:
            local_file(f,link)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refit',nargs=2,type=Path)
    parser.add_argument('--refresh-viewer',action='store_true')
    args=parser.parse_args()
    history=audit()
    measurements=scores()
    check(measurements==read(BASE/'scores.json'),'pilot predictions and counts')
    check(history==read(BASE/'audit.json'),'historical audit')
    check([v['no_clock']for v in history['d3']['arms'].values()]==[19,17,17],'D3')
    check(history['d3']['union']==22 and len(history['d3']['common_reads'])==5,'action errors')
    check([(r['peak_diff'],r['later_diff'])for r in history['memory']['pairs']]==
          [(925,219),(728,353),(10,10)],'phase comparison')
    check(history['earlier']['space_under_4gib_if_two']==795611136,'capacity')
    check(history['earlier']['inkling_startup_slots']=={'2048':0,'1024':144,'512':251},'slot probe')
    check([k['pct'][6]for k in history['control']['by_length'].values()]==[47.323,99.472,99.556],'sequence')
    m=measurements['messages']
    check(m['binary']['cross']['raw']==[1248,4] and m['binary']['native']['paired']==[1280,320],'communication')
    check(m['float32']['others']=={'raw':[659,1],'direct':[2024,157],'pivot':[1607,46]},'bridges')
    check(history['control']['semantic']=={'binary':[3072,768],'float32':[3063,762]},'typed transfer')
    rows=read(BASE/'registry.json')
    links=registry(rows)
    viewer(dict(register=rows,msg=m,seeds=measurements['setup']['seeds'],
                audit=history,samples=read(BASE/'samples.json')),args.refresh_viewer)
    if args.refit:
        for file, ref in zip(args.refit,('predictions.json','probe-results.json')):
            check(read(file)==read(BASE/ref),f'{ref} differs, keep both versions for investigation')
        print('Both full prediction streams and metadata repeat.')
    print(f'Asterwick 7.0 passed. {len(rows)} decisions, {links} evidence paths, 25 references, two CPU pilots, one follow-up, six archived traces, 96 D3 attempts.')


if __name__=='__main__':
    main()
