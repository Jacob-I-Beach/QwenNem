"""Independent decoding and grading. Python 3.10+, standard library only."""
from itertools import product
import json
import hashlib
from pathlib import Path

BASE = Path(__file__).resolve().parent
SEEDS = [11, 23, 37, 53, 71]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def check(test, why):
    if not test:
        raise ValueError(why)


def counts(pred, answer, width=4):
    check(len(pred) == len(answer) and len(pred) % width == 0, 'length of predictions')
    check(set(pred) <= set('0123'), 'invalid predicted value')
    return [sum(x == y for x, y in zip(pred, answer)),
            sum(pred[k:k+width] == answer[k:k+width] for k in range(0, len(pred), width))]


def exact_rows():
    """Require all 256 combinations to survive their actual codecs."""
    words = 'clay jade gold ruby'.split()
    labels = 'north east south west'.split()
    sizes, rows, train = [], [], []
    for i in range(256):
        digits = f'{i:08b}'
        fields = [int(digits[k:k+2],2) for k in (0,2,4,6)]
        english = ' '.join(f'{k} is {words[v]}.' for k,v in zip(labels,fields)).encode()
        short = ''.join(map(str, fields)).encode()
        packet = bytes([sum(d*(4**(3-k))for k,d in enumerate(fields))])
        decoded = dict(piece.split(' is ')for piece in english.decode()[:-1].split('. '))
        check([words.index(decoded[k])for k in labels] == fields, 'English')
        check(list(map(int,short.decode())) == fields, 'characters')
        check([packet[0] // d % 4 for d in [64,16,4,1]] == fields, 'packed')
        if sum(fields) % 4 == 0:
            rows.append(short.decode())
            sizes.append(len(english))
        else:
            train.append(short.decode())
    check(len(rows)==64 and len(set(rows + train))==256,'split')
    for i in range(4):
        for j in range(i):
            check(len({(r[i],r[j])for r in rows})==16,'pairs')
            check(all(sum((r[i],r[j])==(a,b) for r in rows)==4
                      for a,b in product('0123', repeat=2)), 'balance')
    return ''.join(train), ''.join(rows), sizes


def summarize(rows, cols):
    return {key:[sum(r[key][i]for r in rows) for i in range(2)] for key in cols}


def message_scores(data):
    train, test, sizes = exact_rows()
    shifted = ''.join(str((int(x)+1)%4)for x in test)
    out = {'exact':dict(tested=256, mean_sentence_bytes=sum(sizes)/len(sizes),
                         compact_bytes=4, packet_bytes=1)}
    for kind in ['binary','float32']:
        jobs=data[kind]
        check([r['seed']for r in jobs['trials']]==SEEDS,'missing seed')
        group=[]
        for r in jobs['trials']:
            group.append(dict(seed=r['seed'], unique=r['unique'], train=counts(r['train'],train),
                              paired=counts(r['paired'],test),zero=counts(r['zero'],test),
                              replaced=counts(r['changed'],test),donor=counts(r['changed'],shifted)))
        pairs = jobs['pairs']
        check(len(pairs)==20 and {(r['sender'],r['receiver'])for r in pairs} ==
              {(a,b)for a,b in product(SEEDS,repeat=2)if a!=b},'directions')
        check(all(r['zero'][0]==64 for r in group), 'zero baseline')
        columns = ['raw'] if kind=='binary' else ['raw','direct','pivot']
        scored=[dict(sender=r['sender'],receiver=r['receiver'],**{k:counts(r[k],test) for k in columns})
                for r in pairs]
        excluded=[r for r in scored if SEEDS[0] not in (r['sender'],r['receiver'])]
        check(len(excluded)==12,'excluded reference')
        out[kind] = dict(trials=group,pairs=scored, native=summarize(group,['train','paired','zero','replaced','donor']),
                         cross=summarize(scored,columns),others=summarize(excluded,columns))
    o=out['float32']['others']
    out['bridge_delta_pp']={m:round(100*(o[m][0]-o['raw'][0])/(12*256),3) for m in ('direct','pivot')}
    return out


def correct_trace(n):
    def run(i,steps):
        for step in steps:
            if step == 1:
                i=(i+1)%4
            if step == 2 and i<2:
                i=1-i
        return str(i)
    return ''.join(run(i,steps) for steps in product(range(3), repeat=n) for i in range(4))


def recur_scores(trials):
    train=correct_trace(4)
    expected=correct_trace(7)
    donor=''.join(expected[i+1:i+4]+expected[i]for i in range(0,len(expected),4))
    check(len(expected)==8748 and len(train)==324 and all(a!=b for a,b in zip(expected,donor)),'recurrence targets')
    out={}
    for mode in ('final','steps'):
        rows=[]
        for r in trials:
            if r['objective']!=mode:
                continue
            counts_for={key:counts(r[key],expected)[0]for key in ('normal','reset','swap','early')}
            counts_for['donor']=counts(r['swap'],donor)[0]
            counts_for['state_test']=(min(counts_for['normal'],counts_for['donor'])>0.9*len(expected)
                and counts_for['normal']-counts_for['swap']>=0.5*len(expected))
            rows.append(dict(seed=r['seed'],train=counts(r['train'],train)[0],**counts_for))
        check([r['seed']for r in rows]==SEEDS,'wrong seed')
        out[mode]=dict(trials=rows,sums={key:sum(r[key]for r in rows)
            for key in ('train','normal','early','reset','swap','donor','state_test')})
    return out


def scores():
    raw=read(BASE/'predictions.json')
    check(raw['source']==sha(BASE/'pilot.py') and raw['protocol']==sha(BASE/'protocol.md'),'pilot revision')
    check(raw['seeds']==SEEDS and len(raw['recurrence'])==10,'pilot design')
    return dict(setup={key:raw[key]for key in ['python','numpy','seeds','source','protocol']},
                messages=message_scores(raw['communication']), recurrence=recur_scores(raw['recurrence']))


if __name__=='__main__':
    print(json.dumps(scores(),indent=1))
