"""Repeat the CPU calculations, test unseen-demand independence and check route scaling algebra."""
from trace_study import *
import stress,shutil
def main():
    ix,sizes,params=pools();pid=ix[:NE];unit=sizes[:NE]
    raw=read(OUT/'offline-results.json');neg=read(OUT/'history-stress.json')
    base=read(ORIG/'expert-cache-replay.json')['arms']
    comparisons=0
    for k in 'BC':
        z=raw['arms'][k]
        assert z==arm(k,base[k],ix,sizes)
        assert neg['arms'][k]==stress.run(k,pid,unit)
        old,_,mask,_=traces(k+'-draft')
        live,ranks,_,_=traces('new-'+k)
        assert np.all(np.diff(ranks,axis=-1)<=0)
        assert (np.abs(ranks.sum(-1)-1)<1e-6).all()
        changed=live.copy()
        changed[320:]=changed[320:]//256*256+(changed[320:]%256+31)%256
        for name,p in z['placement'].items():
            assert sum(b[2] for b in p['blocks'])==p['hits']
            assert sum(b[3] for b in p['blocks'])==p['later_bytes']
            assert sum(b[1] for b in p['blocks'])*320==p['uses']
            assert p['initial_bytes']+p['later_bytes']==p['total_bytes']
            assert p['uses']==z['scored_output_positions']*320
            alt=replay(old,changed,mask[:NE],pid,unit,name)
            assert p['blocks'][:4]==alt['blocks'][:4]
            assert p['blocks'][4][3]==alt['blocks'][4][3]
            comparisons+=1
        bf=z['placement']['blend_bounded'];rf=z['placement']['rolling_bounded']
        assert bf['total_bytes']==rf['total_bytes'] and bf['hits']>rf['hits']
        assert neg['arms'][k]['0']['use_prior'] and not any(v['use_prior'] for j,v in neg['arms'][k].items() if j!='0')
        d=z['width_proxies']
        assert sorted(d['prior_donors_k6']+d['prior_recipients_k16']+d['unchanged_k8'])==list(range(40))
        assert d['assignment_count']==40*8 and d['selected_encoded_bytes']==520*1024**2
        val=ranks[64:,:,-2:].sum(-1)
        assert abs(val[:,d['prior_donors_k6']].sum()/(40*len(val))-d['fraction_of_total_trunk_mass_removed'])<1e-12
    rng=np.random.default_rng(48296)
    q=rng.random((512,256));q/=q.sum(-1,keepdims=True);q=np.sort(q)[:,::-1]
    for r in [4,6,8,10,12,16,24,32]:
        a=q[:,:r];mass=a.sum(-1,keepdims=True)
        rescaled=(a/mass)*(mass/q[:,:8].sum(-1,keepdims=True))
        assert np.allclose(rescaled,a/q[:,:8].sum(-1,keepdims=True),atol=1e-12,rtol=0)
        if r==8:assert np.array_equal(a/mass,rescaled)
    checks={'baseline_reproductions':6,'placements':2,'positions':sum(b['scored_output_positions']for b in raw['arms'].values()),
            'scored_layer_expert_uses':sum(b['placement']['rolling']['uses'] for b in raw['arms'].values()),
            'future_change_prefix_checks':comparisons,'shifted_negative_controls':16,'matched_priors':2,'synthetic_normalization_identities':4096,
            'byte_and_count_conservation':True,'repeated_full_replay_and_stress_exact':True,'new_inference_calls':0,'training_dollars':0,
            'note':'Reproducibility and logical tests only. No direct claim about model performance.'}
    save(OUT/'checks.json',checks);print(checks)
if __name__=='__main__':main()
