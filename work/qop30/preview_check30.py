"""Use the real Desktop backend and simulated model replies. Do not make live requests."""
from preview30 import *
import agent29 as a
variant="--preview" in sys.argv
if variant:d.n.RUNTIME=prepared()
d=a.d
raw_stats=[]
markers=['QA-SAMPLE-ONE-v9','QA-SAMPLE-TWO-v9','QA-SAMPLE-THREE-v9']
def stats(g,q):
 keys=['model','reasoning_effort','temperature','top_k','top_p','min_p','max_tokens','max_completion_tokens','presence_penalty','frequency_penalty','repeat_penalty','thinking_budget','enable_thinking','preserve_thinking']
 state={k:q[k]for k in keys if k in q and type(q[k])in (int,bool,str,float)}
 state['extra']={k:v for k,v in (q.get('chat_template_kwargs')or{}).items()if k in keys}
 state['tools']=len(q.get('tools',[]));state['turn']=g.turn
 state['messages']=len(q['messages'])
 state['markers']=[(m['role'],k,i)for m in q['messages']for k in ['content','reasoning_content','reasoning']for i,u in enumerate(markers)if u in str(m.get(k,''))]
 return state
def stub(g,q,phase,names):
 if phase=='auxiliary':return d.prev.demo(g,q,phase,names)
 if g.turn==0 and len(g.views)==1:
  out=d.n.cassette(tool=('read_file',dict(file_path=str(g.w/'memo.txt'))));mark=0
 else:
  out=d.n.cassette('Water.'if not g.turn else'W.');mark=1+g.turn
 first=json.loads(out[0][6:])
 first['choices'][0]['delta']={'role':'assistant','reasoning_content':markers[mark]}
 return [('data: '+d.n.compact(first)+'\n\n').encode(),*out]
with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
 root=Path(folder).resolve(strict=True)
 assert root.parent==Path(tempfile.gettempdir()).resolve(strict=True) and not root.is_symlink() and root.name.startswith('run-')
 a.setup(root);original=d.n.decide;d.n.demo=stub
 def capture(g,q):
  if 'mcp__local_workbench__read_source' in d.n.compact(q.get('tools',[])):raw_stats.append(stats(g,q))
  return original(g,q)
 d.n.decide=capture
 jobs={'97':dict(prompts=['What word is in memo.txt?','Which letter did the word start with?'],files={'memo.txt':'Water.'})}
 d.drv.e.batch(root/'isolated',jobs,['97A'],False,limit=18)
 print('Foreground and hint packets',[(x.get('reasoning_effort'),x.get('temperature'))for x in raw_stats])
 print('Simulated stops', [(v['stop'],v['final']) for v in read(root/'isolated/97A.json')['events']])
print('purged',not root.exists())
active=[x for x in raw_stats if x.get('reasoning_effort')=='xhigh']
hints=[x for x in raw_stats if x.get('reasoning_effort')=='none']
assert len(active)==3 and all(c['max_tokens']==32768 for c in active)
assert all('temperature'not in q for q in hints)
assert any(v[1]=='reasoning_content'for v in active[-1]['markers'])
if variant:assert all(all(q.get(key)==value for key,value in ACTIVE.items())for q in active)
else:assert all(all(key not in q for key in ACTIVE)for q in active)
save(OUT/('preview.json'if variant else'ordinary.json'),dict(preview=variant,profile=sha(d.n.RUNTIME/PROVIDER),packets=raw_stats,scope='Synthetic marker fields only. Disposable daemon and two-turn fixture. No actual model response.'))
