"""Inference on the fixed, nonthinking prompt. No answers or test targets are loaded."""
from local import *
import course
import transfer_diagnostic as path
from transfer_diagnostic import torch
@torch.no_grad()
def main():
    path.check()
    data=path.train.parent.States(RUN/'parity-base')
    assert len(data.rows)==24 and not any(r['spans']for r in data.rows)
    g=path.train.Experiment()
    def infer(mode):
        g.mode=mode
        result=[];pos=course.TOKEN
        for i,row in enumerate(data.rows):
            halt()
            x=data.get(i,31)
            logits=g.pair(g.advance(x,32,39,grad=False)).float()
            others=torch.cat((logits[:pos],logits[pos+1:]))
            result.append(dict(id=row['id'],top=int(logits.argmax()),gap=float(logits[pos])-float(others.max()),log_odds=float(logits[pos])-float(torch.logsumexp(others,0))))
        return result
    d=dict(base=infer('off'))
    write(ROOT/'transfer.json',d)
    for arm in ('varied','single'):
        path.load(g,arm)
        for suffix,mode in [('factor','factors'),('quantized','grad')]:
            d[arm+'-'+suffix]=infer(mode)
            write(ROOT/'transfer.json',d)
            log('replay done',arm,suffix)
if __name__=='__main__':main()
