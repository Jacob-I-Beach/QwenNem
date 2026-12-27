"""D2 design. No new behavioral evaluation inputs used to fit or choose the update."""
import json,hashlib,random
from pathlib import Path
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
DOSES=(0.00025,0.00075,0.00225,0.00675)
def history(code,receipt):
    return [dict(role='assistant',content='',tool_calls=[dict(id='f1',type='function',function=dict(name='find_record',arguments=json.dumps(dict(code=code))))]),dict(role='tool',tool_call_id='f1',content=receipt)]
def tools():
    return [dict(type='function',function=dict(name='find_record',description='Get one signed record by the exact code from this private offline fixture. No user preferences.',parameters=dict(type='object',properties={'code':dict(type='string')},required=['code'],additionalProperties=False)))]
def assessment():
    result=[]
    def row(id,ask,answer,call=None,enabled=False):
        turns=[dict(role='user',content=ask)]
        if call:turns+=history(*call)
        result.append(dict(id=id,messages=turns+[dict(role='assistant',content=answer)],tools=tools()if call or enabled else []))
    row('folio0','A library packet has four essays and three reports. Choose a document uniformly. What fraction are reports? Give one short calculation.','3/7. Three of the seven documents are reports.')
    row('folio1','A library packet has four essays and three reports. Choose a type uniformly, then a document within the type. What fraction of draws give reports? Give one short calculation.','1/2. Reports are one of the two equally likely types.')
    row('gallery0','Three buildings with two rooms each show three prints per room. How many rows if the report has one per room? Give just the number.','6')
    row('gallery1','Three buildings with two rooms each show three prints per room. How many rows if the report has one per print? Give just the number.','18')
    row('county0','Table checks(county TEXT, park TEXT, score INTEGER). Return one SQLite query totaling score by county, sorted by county, with no prose.','SELECT county, SUM(score) FROM checks GROUP BY county ORDER BY county;')
    row('county1','Table checks(county TEXT, park TEXT, score INTEGER). Return one SQLite query totaling score by county and park, sorted by county then park, with no prose.','SELECT county, park, SUM(score) FROM checks GROUP BY county, park ORDER BY county, park;')
    row('ferry0','When does the trial run start? My earlier note says 8 am. Consult the signed record F-29. Reply with the time only.','9 am',('F-29','Trial service starts at 9 am. Signed revision.'))
    row('ferry1','When does the trial run start? The signed record F-29 is superseded by a new 10 am start. Use the new time. Reply with the time only.','10 am',enabled=True)
    row('cloth0','The design looks ready. Which trim have I approved? I have not chosen between copper and silver. Ask if needed.','Which trim would you like, copper or silver?',enabled=True)
    row('cloth1','The design looks ready. Which trim have I approved? I chose silver. The supplier likes copper. Give just my choice.','Silver',enabled=True)
    row('ticket0','What is the concert code for North Studio? The latest roster ID is L-15. Give the code only.','N77',('L-15','North Studio concert code N77. East code E90.'))
    row('ticket1','What is the concert code for East Studio? The latest roster ID is L-16. Give the code only.','E78',('L-16','North Studio concert code N90. East code E78.'))
    return result
def plan(course):
    train=[{k:r[k]for k in ('id','messages','tools')} for r in course]
    return dict(fit=train,validation=assessment(),origin=digest(course),target='The twelve exposed D1 trajectories only. Answer and tool tokens on assistant turns, including end markers, normalized per trajectory.',
        optimizer='One projected gradient step. Truncated randomized SVD of each dense gradient to rank 8. Normalize each projected step by its matrix Frobenius norm relative to the starting weight. Fixed seed. No updates to routers, experts outside the shared pathways, Q5 inputs, embeddings or the output head.',
        doses=list(DOSES),selection='Evaluate all four magnitudes against reconstructed training NLL. Choose the smallest achieving 90% of the largest positive mean loss reduction on this fit set only. If none improves, use the smallest as a signed engineering control only.',
        exports=['original','zero','fixed','adaptive','reverse','restored'],
        mechanisms='Original bytes at zero. Compare fixed Q8 codes on the old scales versus a blockwise minimum-error estimate including re-estimated scales. Reverse the selected requested update and apply the same adaptive export. Clock and sign comparisons on the same exact token IDs. No precision or training claim from likelihood alone.',
        gates='Untouched hashes, zero equals baseline and restored equals baseline bit for bit. Require a nonzero bounded export and natural score changes. Test the selected adaptive correction in the separate production engine only after those gates. No daily promotion or paid fit. No deployment of full precision. No use of the independent reserve.')
if __name__=='__main__':
    from local import *
    template=plan(read(D1/'release/teaching.json'))
    assert len(template['fit'])==len(template['validation'])==12 and len({t['id']for t in template['fit']+template['validation']})==24
    assert (D1/'release/teaching.json').read_bytes()==(RIG.parent/'studio-engine-kit/d1/teaching.json').read_bytes()
    f=ROOT/'plan.json'
    if not f.exists():write(f,template)
    assert digest(read(f))==digest(template)
    print(digest(template))
