"""Check how much the actual Q8 effects differ from adding the two rounded changes."""
from paths19 import *
import learn19 as study
np=study.np
def metrics():
    ds=study.data.Data(study.A/'train'/'base')
    b,parts=study.components(ds)
    delta={k:study.native(k).astype('d')for k in ('truth','opening','both')}
    sum_separate=delta['truth']+delta['opening'];combined=delta['both'];error=combined-sum_separate
    def summary(array,ref):
        return dict(rms=float(np.sqrt(np.mean(array**2))),relative=float(np.linalg.norm(array)/np.linalg.norm(ref)),
                    max=float(abs(array).max()),cosine=float(np.vdot(ref,ref-array)/(np.linalg.norm(ref)*np.linalg.norm(ref-array))))
    doc=dict(weights=summary(error,combined),states=summary(b@error.T,b@combined.T))
    for k,(a,m)in parts.items():
        effect=lambda h:(a*(b@h.T)).sum(1)
        v=summary(effect(error),effect(combined))
        v['disagree']=int(((effect(combined)+m>0)!=(effect(sum_separate)+m>0)).sum())
        doc[k]=v
    doc['design']='Post-hoc diagnostic on the training prefix states. Numerator is the norm of the combined edit after rounding minus the sum of the two separately rounded edits. Denominator is the combined rounded edit norm. Also apply those errors to the observed states and the local gradient approximation. No inference gain credited.'
    return doc
if __name__=='__main__':
    d=metrics();print(d);save(OUT/'rounding-check.json',d)
