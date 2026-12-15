"""A local guide to the snapshot. Link only to reviewable files, never to executable launchers."""
from pathlib import Path
from urllib.parse import quote
import html,collections
esc=html.escape
FAMILY={
  'Guides and data':'training-data human-feedback feedback-batch-01 feedback-audit-01',
  'Weights and routing':'activation-stability daily-controls expert-stability shared-transfer weight-transfer supervision divergence-study routing-observer routing-research reasoning-width',
  'Serving and context':'backend-study clarification-4060 phase-memory memory-study adaptive-verification local',
  'Agent behavior':'action-study auto-format chat-audit decision-replay decision-stage evidence-recovery initiative math-audit paired-projects selective-answer selective-live self-correction source-verification tool-catalog tool-discovery turns',
  'Comparisons':'evaluation field-study flagship-match four-way route-transfer workflow-study'}
def family(d):
    for name,words in FAMILY.items():
        if d.removeprefix('Qwen4-')in words.split():return name
    return 'Other work'
def make(paths,local):
    dirs=collections.defaultdict(list);cards=[]
    for rel in sorted(paths):
        p=Path(rel)
        if p.parts[0]=='outputs'and len(p.parts)>=3 and p.suffix in ['.md','.html','.pdf','.json']and p.name not in ['LICENSE.md']:
            if len(p.parts)==3 or p.name in ['teacher-plan.md','review.md','report.md','report.html']:dirs[p.parts[1]].append(rel)
    def link(path,name):return '<a href="'+quote(path,safe='/.-_')+'">'+esc(name)+'</a>'
    prefs=['report.md','report.html','explorer.html','Student-R1.md','general-agent.md','curriculum-map.md','batch-01/review.md','batch-01/teacher-plan.md','research-guide.md','methods.md','precision-and-throughput.md','live-results.md','catalog.md','tensor-atlas.html','Desktop-media.md','Phone-and-lifecycle.md','Math-turn-review.md','README.md','chat-cards.md','review-key.md']
    for name,docs in sorted(dirs.items()):
        rel={p.split('/',2)[-1]:p for p in docs}
        chosen=[w for w in prefs if w in rel]
        chosen.extend([w for w in rel if w.endswith(('.html','.md','.pdf')) and w not in chosen])
        if not chosen:chosen=[next(iter(rel))]
        tag=family(name);title=name.removeprefix('Qwen4-').replace('-',' ').capitalize()
        cards.append((tag,title,'<article data-area="'+esc(tag)+'"><small>'+esc(tag)+'</small><h3>'+esc(title)+'</h3><div>'+''.join(link(rel[k],k.split('/')[-1].rsplit('.',1)[0].replace('-',' ').capitalize()) for k in chosen)+'</div></article>'))
    root=[('outputs/local-assistant-project-brief.md','Current brief'),('outputs/local-AI-master-roadmap.md','109 research questions'),('outputs/2025-flagship-research-brief.md','Reference models'),('outputs/local-RLHF-rubric-v1.md','Grading rubric'),('outputs/Qwen4-daily-controls/explorer.html','Newest experiment'),('outputs/Qwen4-expert-stability/explorer.html','Prior results')]
    root.extend([('outputs/flagship-model-research.pdf','Original research'),('outputs/evidence-and-compute-research.pdf','Context experiments')])
    base='Share/'if local else''
    first=link(base+'QwenNem - research program.md','Consolidated program')
    if local:first+=link(base+'QwenNem - AI review.zip','Review ZIP')+link('Omissions.md','Boundaries')+link('SOURCE.tsv','Inventory')
    opts=''.join('<option>'+esc(t)+'</option>' for t in sorted({x[0]for x in cards}))
    return ("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen'Nem · Research library</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f4f0;color:#152c31;font:16px/1.55 system-ui,sans-serif}header{background:#12353d;color:white}main,.hero{max-width:1140px;margin:auto;padding:32px 24px}h1{font:normal clamp(42px,6vw,74px)/1.05 Georgia,serif;letter-spacing:-2px;margin:14px 0}h2{font-size:24px;margin:0 0 12px}h3{margin:5px 0 13px;font-size:20px;line-height:1.2}small{font-size:11px;font-weight:700;letter-spacing:.13em;text-transform:uppercase;color:#3f666a}header small{color:#a6e3d0}header p{max-width:730px;color:#d9e9e9}a{color:#065b5e;text-decoration:underline;text-underline-offset:4px;margin-right:14px;display:inline-block;padding:4px 0;font-weight:560}nav a{background:#d9f4e9;color:#103941;text-decoration:none;margin:4px 8px 4px 0;padding:9px 14px;border-radius:7px;font-size:15px}section{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}article{min-width:0;background:white;border:1px solid #d3dfdc;border-radius:11px;padding:18px}article a{font-size:14px;overflow-wrap:anywhere;max-width:100%}form{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:24px 0 15px}input,select{background:white;font:inherit;color:inherit;padding:10px 12px;border:1px solid #acbfbb;border-radius:7px;max-width:100%}input{flex:auto}a:focus-visible{outline:3px solid #c56723}footer{margin-top:24px;color:#526c71;font-size:14px}output{font-size:14px}footer a{font-size:14px}p{margin:8px 0 18px}
</style><header><div class="hero"><small>Private assistant research · 8 GB GPU</small><h1>Qwen'Nem</h1><p>Start with the program for a single reading file. Use the study library to inspect the measurements behind each decision.</p><nav>"""+first+"""</nav></div></header><main><h2>Research program</h2><div>"""+''.join(link(p,n)for p,n in root if p in paths)+"""</div><form onsubmit="return false"><input id="q" aria-label="Search studies" placeholder="Search studies"><select id="f" aria-label="Filter area"><option value="">All areas</option>"""+opts+"""</select><output id="n"></output></form><section>"""+''.join(x[2]for x in sorted(cards))+"""</section><footer>Offline review copy. Model weights and personal app history stay outside the review archive. Open Markdown files in a text editor if the browser downloads them. Uses RustingStrata by Vasyl Trefilov.</footer></main><script>
const q=document.querySelector('#q'),f=document.querySelector('#f'),n=document.querySelector('#n');function update(){let size=0;document.querySelectorAll('article').forEach(c=>{c.hidden=(!!f.value&&f.value!==c.dataset.area)||!c.textContent.toLowerCase().includes(q.value.toLowerCase().trim());if(!c.hidden)size++});n.textContent=size+' studies'}q.oninput=f.onchange=update;update()
</script></html>""").encode()
