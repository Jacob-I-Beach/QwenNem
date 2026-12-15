"""Frozen local MCP. Never request a remote site. Both readers see the same snapshot."""
from pathlib import Path
import json, hashlib, sys, re
from urllib.parse import urlsplit
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEST=ROOT/'outputs/Qwen4-source-verification'
TOOLS=ROOT/'outputs/Qwen4-local/tools'
sys.path[:0]=[str(TOOLS),str(HERE)]
from reader import structured
import public_sources as ps
import workbench
from local_notes import serve_mcp

def sha(b):return hashlib.sha256(b).hexdigest()
def load(file):return json.loads(file.read_text(encoding='utf-8-sig'))
def save(file,x):
    file.parent.mkdir(parents=True,exist_ok=True)
    tmp=file.with_suffix('.partial')
    tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    tmp.replace(file)

refs=load(ROOT/'outputs/Qwen4-human-feedback/batch-01/tool-reproductions.json')['configuration_reader']
def make_sources():
    docs={}
    for code,r in zip(('G','O'),refs):
        name=r['model']
        p=ROOT/'work/qwen-human-feedback'/('config-'+name.split('/')[-1]+'.json')
        b=p.read_bytes();assert sha(b)==r['sha256']
        docs[code]=dict(title=name+' — release config.json',url=r['pinned_url'],raw=b.decode(),typ='text/plain',sha256=sha(b))
    # One row per series property and one column per trim. Release numbers deliberately similar.
    for suffix,slots in [('A',(72,45,100)),('B',(72,100,45))]:
        rows=[['Tray','Kite S','Kite X','Kite XL'],
            ['Sheet capacity (sheets)']+list(slots),['Max sheet width (mm)',220,298,320],
            ['Tray mass (kg)',1.1,1.7,2.1],['Rear feed', 'No','Yes','Yes'],['Finish','White','Slate','Sand'],
            ['Service interval (months)',12,18,24],['Spare dividers',3,4,4]]
        # Distinct source bytes, identical URL per counterfactual environment.
        raw='<html><head><title>Kite studio trays | Series 6</title></head><body><h2>Tray specifications</h2><table>'
        for i,row in enumerate(rows):
            raw+='<tr>'+''.join('<{0}>{1}</{0}>'.format('th' if i==0 or j==0 else 'td',x) for j,x in enumerate(row))+'</tr>'
        raw+='</table></body></html>'
        docs['T'+suffix]=dict(title='Kite S / X / XL studio tray catalog, edition 6',url='https://catalog.example.test/studio/kite-v6',raw=raw,typ='text/html',sha256=sha(raw.encode()))
    return docs
DOCS=make_sources()

class Archive:
    def __init__(self,domain,arm):
        assert domain in ('model','tray','flip') and arm in ('passage','structured')
        self.arm=arm
        self.docs={k:DOCS[k] for k in (['G','O'] if domain=='model' else ['TA' if domain=='tray' else 'TB'])}
    def dispatch(self,name,args):
        if name=='search_sources':
            q=set(ps.words(str(args.get('query',''))));domain=args.get('domain','').lower()
            ranked=sorted(self.docs.values(),key=lambda d:-len(q.intersection(ps.words(d['title']))))
            hits=[dict(title=d['title'],url=d['url'],index="Frozen project archive") for d in ranked
                  if not domain or urlsplit(d['url']).hostname==domain]
            return dict(status="found" if hits else "no_results",results=hits,warnings=[],next="Open a relevant source to see its contents.")
        if name=='read_source':
            u=str(args.get('url','')).split('#')[0].strip().rstrip('/')
            d=next((d for d in self.docs.values() if d['url']==u),None)
            if d is None:return dict(url=u,status='not_in_archive',passages=[])
            focus=ps.clean_query(args.get('focus',''))
            with patch.object(ps,'download',return_value=(u,d['raw'],d['typ'])):
                baseline=workbench.call(name,{'url':u,'focus':focus})
            # Common envelope, deterministic replay clock. Only the passages/status can differ.
            baseline.pop('retrieved_utc',None)
            if self.arm=='structured':
                try:rows=structured(d['raw'],d['typ'])
                except (ValueError,TypeError):return baseline
                baseline.update(status='passages',passages=rows)
            return baseline
        if name not in ('workspace_inventory','verify_text_file','compute_check'):raise ValueError('Outside study tools')
        return workbench.call(name,args)
if __name__=='__main__':
    assert len(sys.argv)==3
    serve_mcp('local_workbench',workbench.TOOLS,Archive(*sys.argv[1:]).dispatch)
