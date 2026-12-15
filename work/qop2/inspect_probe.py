from fixtures import *
import numpy as np
LOGIT=np.dtype([('i','<u4'),('width','<u2'),('row','<u2'),('fingerprint','<u8')])
ITEM=np.dtype([('id','<u2'),('gpu','u1'),('pad','u1'),('w','<f4')])
ROUTE=np.dtype([('i','<u4'),('layer','<u2'),('k','<u2'),('items',ITEM,(8,))])
RAW=np.dtype([('i','<u4'),('logit','<f4',(40,256))])
def parse(dir,expected_n=None):
    header=read(dir/'header.json');committed=read(dir/'commit.json')
    if expected_n is not None:assert committed['count']==expected_n,(dir,expected_n,committed)
    vocab=header['vocab']
    assert (dir/'prefill.f32').stat().st_size==4*vocab
    assert np.isfinite(np.fromfile(dir/'prefill.f32','<f4')).all()
    assert (dir/'logits.bin').stat().st_size%LOGIT.itemsize==0
    a=np.fromfile(dir/'logits.bin',LOGIT);N=len(a)
    assert N>0 and np.all(np.diff(a['i'].astype('int64'))>0) and np.all(a['row']<a['width'])
    assert (dir/'routes.bin').stat().st_size==N*40*ROUTE.itemsize,(N,dir)
    b=np.fromfile(dir/'routes.bin',ROUTE)
    b=b[np.lexsort((b['layer'],b['i']))].reshape(N,40)
    assert np.all(b['i']==a['i'][:,None]) and np.all(b['layer']==np.arange(40)[None,:]) and np.all(b['k']==8)
    assert np.all(b['items']['pad']==0)
    sel=b['items']['id'].astype('int32')
    assert np.all(sel<256) and np.all(np.diff(np.sort(sel,axis=2),axis=2)>0)
    flags=b['items']['gpu'];truth=b['items']['w'].astype('float64')
    assert np.isfinite(truth).all() and np.all(truth>=0)
    resident=np.zeros((40,256),bool)
    for l,items in enumerate(header['placement'][:40]):resident[l,items]=True
    assert np.array_equal(resident[np.arange(40)[None,:,None],sel],flags)
    good=a['i']<committed['count']
    # First prediction belongs to prefill. A possible un-emitted EOS prediction is excluded.
    report=dict(sequence_fingerprint=committed['sequence_fp'],prefill_bytes_sha256=sha(dir/'prefill.f32'),prefill_fp=header['prefill_fp'],
      logit_sequence_sha256=sha(dir/'logits.bin'),native_top8_sha256=sha(dir/'routes.bin'),placement_sha256=digest(compact(header['placement']).encode()),
      placements=sum(map(len,header['placement'])),observation=header['shadow'],target_predictions=N,
      committed_target_positions=int(good.sum()),unobserved_after_prefill=committed['count']-1-int(good.sum()),
      batch_widths=sorted(map(int,set(a['width'].tolist()))),max_abs_mass_error=float(abs(truth.sum(-1)-(header['scale'] or 1)).max()))
    assert report['max_abs_mass_error']<1e-5
    assert report['unobserved_after_prefill']==0 and np.array_equal(a['i'][good],np.arange(1,committed['count'])),(report,dir)
    stats=None
    if header['shadow']:
        assert (dir/'scores.bin').stat().st_size==N*RAW.itemsize
        x=np.fromfile(dir/'scores.bin',RAW)
        assert np.array_equal(x['i'],a['i'])
        logits=x['logit'].astype('float64')
        assert np.isfinite(logits).all()
        if header['sigmoid']:raw=1/(1+np.exp(-logits))
        else:raw=np.exp(logits-logits.max(-1,keepdims=True))
        prob=raw/raw.sum(-1,keepdims=True)
        rank=np.argsort(-prob,axis=-1,kind='stable')[:,:,:32]
        ordered=np.take_along_axis(prob,rank,axis=-1)
        selected=np.take_along_axis(prob,sel,axis=-1)
        diff=np.abs(selected/np.maximum(selected.sum(-1,keepdims=True),6.103515625e-5)*(header['scale'] or 1)-truth)
        boundary=ordered[:,:,7]-ordered[:,:,8]
        mismatch=np.any(np.sort(rank[:,:,:8],axis=-1)!=np.sort(sel,axis=-1),axis=-1)
        rankdiff=np.any(rank[:,:,:8]!=sel,axis=-1)
        report.update(score_dump_sha256=sha(dir/'scores.bin'),row_checks=N*40,verified_committed_rows=int(good.sum())*40,
          set_mismatch=int(mismatch.sum()),order_mismatch=int(rankdiff.sum()),weight_max_error=float(diff.max()),
          boundary_ties=int((boundary==0).sum()),boundary_near_1e_6=int((boundary<=1e-6).sum()),min_eighth_ninth_gap=float(boundary.min()))
        if report['set_mismatch'] or report['weight_max_error']>=1e-5:
            raise ValueError(('Routing validation failed',dir,report))
        stats={'prob':ordered[good],'ids':rank[good],'resident':resident[np.arange(40)[None,:,None],rank[good]],'logit_index':a['i'][good]}
    return report,stats
def compare(results,probe):
    a=results[0]
    common=['answer_sha256','finish','prompt_n','generated','input_hash','slots','cache_n']
    if probe:common+=['sequence_fingerprint','prefill_bytes_sha256','logit_sequence_sha256','native_top8_sha256','placement_sha256']
    return [key for key in common if any(r[key]!=a[key]for r in results[1:])]
def selfcheck():
    assert (RAW.itemsize,ROUTE.itemsize,LOGIT.itemsize)==(40964,72,16)
    for k in ('answer_sha256','slots','native_top8_sha256'):
        fake={n:'x' for n in ('answer_sha256','finish','prompt_n','generated','input_hash','slots','cache_n','sequence_fingerprint','prefill_bytes_sha256','logit_sequence_sha256','native_top8_sha256','placement_sha256')}
        assert compare([fake,fake],True)==[] and compare([fake,{**fake,k:'z'}],True)==[k]
if __name__=='__main__':selfcheck()
