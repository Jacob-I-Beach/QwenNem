import re
import numpy as np
from corpus import RESULT,dump
from analyze import read,ci_pair


def main():
    out={}
    for key,suffix in [('1.5B',''),('7B','-7b')]:
        rows=read(RESULT/f'reader-mem{suffix}.jsonl'); assert len(rows)==567
        out[key]={}; t={(r['id'],r['condition']):r for r in rows}
        for group in ('short','integer'):
            ids=sorted({r['id'] for r in rows if group=='short' or r['numeric']}); assert len(ids)==(189 if group=='short' else 53)
            get=lambda m,k:np.array([t[uid,m][k] for uid in ids]); ix=np.random.default_rng(55402).integers(len(ids),size=(5000,len(ids)))
            md=get('medium','em'); ns=get('nested_medium','em')
            out[key][group]={'n':len(ids),'metrics':{m:{k:float(get(m,k).mean()) for k in ('em','f1','complete_sources')} for m in ('medium','nested_medium','gold')},
              'nested_minus_medium_em':ci_pair(ns,md,ix),'nested_minus_medium_f1':ci_pair(get('nested_medium','f1'),get('medium','f1'),ix),
              'helped':int((ns>md).sum()),'harmed':int((ns<md).sum())}
    dump(RESULT/'memory-readers.json',out); print(out)


if __name__=='__main__': main()
