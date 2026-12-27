"""Single-token changes for a controlled, tool-free mechanistic diagnostic."""
from fractions import Fraction as F
def design():
    items=[]
    # Eight variants per domain. Values and nouns vary and option order is balanced.
    names=[('shop','sale'),('club','game'),('farm','crop'),('town','road'),('show','song'),('class','test'),('book','page'),('team','player')]
    for i,(p,k) in enumerate(names):
        a,b=2+i%3,2+(i//2)%3
        items.append(('group',i,(p,k),[str(a),str(a*b)],f'We have {a} unique {p} IDs. Each {p} has {b} unique {k} IDs. Every {k} belongs to just one {p}. How many data rows for a report with one row per '+ '@'+' ID?'))
    for i,(p,k) in enumerate([('bag','ball'),('box','card'),('room','seat'),('jar','bead'),('case','pen'),('class','child'),('deck','tile'),('row','chair')]):
        a,b,m,n=[(3,7,1,5),(4,9,3,2),(6,8,1,6),(6,9,5,2),(5,8,1,3),(4,6,1,5),(3,8,2,1),(5,7,1,4)][i]
        x,y=(F(m,a)+F(n,b))/2,F(m+n,a+b)
        assert x!=y
        items.append(('weight',i,(p,k),[str(x),str(y)],f'Two groups. Each {p} contains several items of type {k}. The first holds {a} items with {m} marked. The second holds {b} with {n} marked. Probability of marked when sampling uniformly by @? When a group is chosen first, draw a random item from that group.'))
    for i,(p,k) in enumerate([('paper','digital'),('spring','summer'),('blue','red'),('east','west'),('day','night'),('art','music'),('city','state'),('train','bus')]):
        a,b=i+5,23-i
        items.append(('source',i,(p,k),[str(a),str(b)],f'Current verified totals for the {k} program and the {p} program are respectively {b} and {a}. What is the total for the @ program?'))
    out=[]
    for domain,i,cues,vals,t in items:
        for rev in (0,1):
            for target in (0,1):
                options=vals[::-1]if rev else vals
                user=t.replace('@',cues[target])+f' Options: 1 means {options[0]}, 2 means {options[1]}. Reply with the option digit alone.'
                out.append(dict(id=f'{domain}{i}{rev}{target}',domain=domain,subject=i,order=rev,cue=target,expected=1+(rev^target),text=user))
    return out
def rows():
    return [dict(id=r['id'],messages=[dict(role='user',content=r['text'])],probe=True,tools=[])for r in design()]
def locked():
    return dict(cases=design(),blocks=[7,15,23,24,27,31,35,38,39],test_at=[15,23,24,31,35,38],
           interventions=['same','opposite','cue','between','last'],
           selection='Even numbered subjects, order equal to subject divided by two modulo two. Both directions. Skip and report if a change is not one token. Keep every generation in the base measurement.',
           meaning='Reset state per synthetic prompt. Fixed expert placement. No drafting or thinking. Observe preference between digit tokens 1 and 2 and unconstrained first token. Probe both option orders. Replace post-block activations over named token spans, leaving every other position unchanged. Controls must reproduce the same target scores with the original states and exchange them with the complete opposite states. These prompts test sensitivity, not broad answer performance or weight learning.')
if __name__=='__main__':
    assert len(design())==len(set(x['text']for x in design()))==96
    print('96 controlled choices')
