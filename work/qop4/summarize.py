from tasks import *
r=read(OUT/'results.json')
for c in ('fresh','known'):
    for p,x in r[c]['summary'].items():
        print(c,p,x['success'],x['total_s'],x['median_s'],x['pass_by_s'],x['successes_per_minute'],x['tokens'],x['missed'])
for p,q in r['fresh']['paired'].items():print(p,q['rescues'],q['losses'],q['sign_probability'])
print('Forks',r['branches']['reject'])
print('Public check issues',r['failed_checks'])
print('Direct',[(p,q['correct'],q['n'],q['at_cap'],q['decode_rate'],q['whole_tokens'],q['reasoning_reencoded'])for p,q in r['direct_pairs'].items()])
for row in read(OUT/'requests.json'):
    if row['mode']=='long' or row['mode']=='sample':print(row['mode'],row['k'],row['key'],round(row['wall_s'],2),row['reasoning_tokens_reencoded'],row['answer'][:80])
for row in read(OUT/'deliveries.json'):
    if row['key'] in ['wrap','parcel'] and row['policy'] not in ['F8','B8','B12']:print('ticket',row['key'],row['policy'],row['decision'],row['delivered'])
