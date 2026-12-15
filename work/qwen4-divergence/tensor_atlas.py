"""Map every named tensor in the two installed public GGUF shards to its runtime operation."""
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=ROOT/"outputs/Qwen4-divergence-study"
sys.path.insert(0,str(HERE.parent/"qwen4-backend"))
from weight_audit import Header,MODELS,QUANT,MIB

UP="https://github.com/RustingStudio/RustingStrata/blob/b53d6db13f420be53b160add1aae7c4763d2f278/src/"
DTYPE={0:"F32",1:"F16",8:"Q8_0",12:"Q4_K",13:"Q5_K",14:"Q6_K",20:"IQ4_NL",23:"IQ4_XS",30:"BF16"}
def catalog():
    rows={}
    def add(group,src,items):
        for name,role in items.items():rows[name]={"subsystem":group,"role":role,"implementation":UP+src}
    add("Token embeddings and logits","model.rs#L780-L801",{
       "token_embd.weight":"Looks up the learned input vector for the current vocabulary token.",
       "output.weight":"Projects the final mixed hidden vector to one score per vocabulary token for next-token selection."})
    add("N-gram embedding and injection","model.rs#L855-L928",{
       "per_layer_token_embd.weight":"Stores the large table of learned n-gram rows. The model hashes recent token IDs, reads rows and combines them into an auxiliary embedding.",
       "ple_key.weight":"Projects the looked-up embedding into per-stream keys that gate its contribution to the residual streams.",
       "ple_value.weight":"Produces the auxiliary value vector injected through the per-stream gates.",
       "ple_norm_key.weight":"Scales the normalized key used in the comparison with each residual stream.",
       "ple_norm_query.weight":"Scales the normalized residual-stream query used to gate the auxiliary embedding.",
       "ple_norm_conv.weight":"Scales the normalized gated vectors before their short causal convolution.",
       "ple_conv1d.weight":"Applies a short, channel-wise causal filter to earlier and current gated n-gram vectors before the residual update."})
    add("Attention projections","model.rs#L1153-L1214",{
       "attn_q.weight":"Projects the hidden input into attention queries and, in this Qwen4 checkpoint, the associated output gates.",
       "attn_k.weight":"Produces key vectors used to score eligible earlier positions.",
       "attn_v.weight":"Produces value vectors that attention combines using its scores.",
       "attn_q_norm.weight":"Provides learned scale factors for per-head query normalization before position rotation and score calculation.",
       "attn_k_norm.weight":"Provides learned scale factors for key normalization before position rotation and caching.",
       "attn_output.weight":"Maps the gated, combined attention-head output back to the model width."})
    add("Sparse attention indexer","model.rs#L1100-L1151",{
       "indexer.q_proj.weight":"Produces the indexer's queries for selecting relevant groups of preceding positions.",
       "indexer.k_proj.weight":"Produces compact index keys used to score groups of past positions.",
       "indexer.q_norm.weight":"Scales normalized index queries used in sparse selection.",
       "indexer.k_norm.weight":"Scales normalized pooled index keys used in sparse selection."})
    add("Recurrent sequence mixer","model.rs#L1022-L1096",{
       "attn_qkv_gate.weight":"Stores the fused input projections for the recurrent mixer's queries, keys, values and output gate. The loader exposes views of the packed rows.",
       "ssm_beta_alpha.weight":"Produces input-dependent update-strength and decay-control signals for the recurrent update. The loader separates the two projections.",
       "ssm_a":"Contains per-head decay coefficients used with the learned step-size signal.",
       "ssm_dt.bias":"Offsets the per-head step-size signal before its softplus transformation.",
       "ssm_conv1d.weight":"Mixes recent projected inputs with a causal depthwise convolution before the recurrent state update.",
       "ssm_norm.weight":"Scales the normalized recurrent head output before its gated projection.",
       "ssm_out.weight":"Projects the recurrent mixer's gated output back to the model width."})
    add("Expert routing","model.rs#L1220-L1288",{
       "ffn_gate_inp.weight":"Scores the 256 routed experts from the current hidden input. The routing rule selects eight for a token.",
       "ffn_gate_inp_shexp.weight":"Produces the scalar gate controlling the shared expert's contribution to this token."})
    for suffix,label,sub in (("exps","a selected routed expert","Routed expert MLP"),("shexp","the shared expert","Shared expert MLP")):
        stack=" The storage stacks all 256 experts." if suffix=="exps" else ""
        add(sub,"model.rs#L1217-L1275",{
          f"ffn_gate_{suffix}.weight":f"Projects the hidden input into the activation gate inside {label}; its activated features multiply the up-projection."+stack,
          f"ffn_up_{suffix}.weight":f"Supplies the value branch of the gated feed-forward transformation in {label}."+stack,
          f"ffn_down_{suffix}.weight":f"Projects the gated intermediate features of {label} back to model width for the combined layer output."+stack})
    for prefix,stream in (("hc_attn_","sequence mixer"),("hc_ffn_","feed-forward branch")):
        add("Residual-stream mixing","model.rs#L779-L841",{
          prefix+"norm.weight":f"Scales the normalized residual streams read by the {stream}.",
          prefix+"down_inject.weight":f"Packs the low-rank read projection and four write-gate projections for the {stream}'s residual streams.",
          prefix+"up.weight":f"Expands the low-rank signal to generate feature-wise gates that mix the residual streams entering the {stream}."})
    for prefix,label in (("output_hc_","final target prediction"),("nextn.hc_head_","draft prediction")):
        add("Residual-stream readout" if prefix=="output_hc_" else "Multi-token prediction","model.rs#L805-L815" if prefix=="output_hc_" else "model.rs#L1003-L1020",{
          prefix+"norm.weight":f"Scales the normalized streams used in the {label} readout.",
          prefix+"down.weight":f"Projects the normalized streams into the low-rank mixing space for {label}.",
          prefix+"up.weight":f"Expands the mixing signal into feature gates that form the hidden vector for {label}."})
    add("Multi-token prediction","model.rs#L1003-L1020",{
      "nextn.eh_proj.weight":"Combines the draft step's normalized token embedding and hidden-stream information into its input.",
      "nextn.enorm.weight":"Scales the draft step's normalized token embedding before combining it with hidden-stream information.",
      "nextn.hnorm.weight":"Scales the preceding normalized hidden streams used by the draft step."})
    return rows

def records():
    audit=json.loads((ROOT/"outputs/Qwen4-backend-study/weight-audit.json").read_text(encoding="utf-8"));roles=catalog()
    files=sorted(MODELS.glob("*"+QUANT+"*.gguf"));assert len(files)==2
    rows=[]
    for shard,path in enumerate(files,1):
        with path.open("rb") as f:h=Header(f.read(24*MIB))
        seq=sorted(h.tensors,key=lambda n:h.tensors[n][0])
        for i,name in enumerate(seq):
            off,ty,dims=h.tensors[name];absolute=h.start+off
            end=h.start+h.tensors[seq[i+1]][0] if i+1<len(seq) else path.stat().st_size
            m=re.fullmatch(r"blk\.(\d+)\.(.*)",name);layer=int(m[1]) if m else None; pattern=m[2] if m else name
            role=roles[pattern];item=audit["tensor_regions"].get(name)
            group=None
            if item:
                group="routed_outputs" if pattern=="ffn_down_exps.weight" else "shared_outputs" if pattern=="ffn_down_shexp.weight" else "mixer_outputs"
                assert item["span_bytes"]==end-absolute
            rows.append({"name":name,"storage_family":pattern,"layer":layer,"scope":"draft block" if layer==40 else "trunk block" if layer is not None else "global",
                         **role,"shape_gguf":list(dims),"encoding":DTYPE[ty],"ggml_type":ty,"elements":math.prod(dims),"shard":shard,
                         "byte_offset_in_shard":absolute,"byte_span_including_padding":end-absolute,"differs_from_stock":bool(item),
                         "different_quantized_bytes":item["changed_bytes"] if item else 0,"experimental_family":group})
    assert len(rows)==912 and len({r["name"] for r in rows})==912 and {r["storage_family"] for r in rows}==set(roles)
    assert sum(r["differs_from_stock"] for r in rows)==78 and sum(r["elements"] for r in rows)==56376690560
    assert sum(r["different_quantized_bytes"] for r in rows)==audit["different_quantized_payload_bytes"]
    return sorted(rows,key=lambda r:(-1 if r["scope"]=="global" else r["layer"],r["name"]))

def publish():
    data=records();OUT.mkdir(parents=True,exist_ok=True)
    payload={"checkpoint":"SC117/Qwen4-35B-A3B-abliterated-UD-GGUF","quant":"UD-IQ4_XS","gguf_rows":len(data),
             "stored_name_patterns":len(catalog()),"evidence":"Locations, sizes and encodings come from local GGUF headers. Functional roles are tied to the runtime. The previous same-quant checksum comparison identifies changed tensors. Individual behavioral roles require interventions.",
             "stock_audit":"../Qwen4-backend-study/weight-audit.json","rows":data}
    (OUT/"tensor-atlas.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    template="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Qwen4 tensor atlas</title><style>
    *{box-sizing:border-box}body{max-width:1280px;margin:32px auto;padding:0 22px 50px;background:#f8faf9;font:16px/1.5 system-ui,sans-serif;color:#142d38}h1{margin:0;font-size:2.15rem;letter-spacing:-.035em}p{max-width:95ch}a{color:#07675e}form{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;padding:15px 0;border-top:1px solid #bccece}label{display:grid;gap:4px;font-weight:600}input,select,button{font:inherit;padding:6px 9px;border:1px solid #9aafb0;border-radius:4px;background:white}button:disabled{opacity:.45}.table{overflow:auto}table{background:white;border-collapse:collapse;width:100%;font-size:.9rem}td,th{text-align:left;padding:9px 10px;border-bottom:1px solid #d5dfdd;vertical-align:top}th{background:#e6efec}td:first-child{font-family:ui-monospace,monospace;white-space:nowrap}td:nth-child(4){min-width:260px}nav{display:flex;gap:12px;align-items:center;margin:12px 0}#status{margin-right:auto}small{display:block;color:#425960}</style></head><body><h1>Qwen4 tensor atlas</h1>
    <p>The installed text-model GGUF contains <strong>912 stored tensors in 49 naming patterns</strong>. Blocks 0 through 39 form the target model. Block 40 is the draft block. Each operation links to the pinned inference implementation. Some paths, including the draft head and sparse indexer, run only under particular settings or context lengths. Temporary activations and the attention cache are created for each request. A particular fact, skill or answer may depend on many of these operations.</p>
    <p>The largest tensor is the n-gram embedding table with 20,480,458,752 stored values. One routed-expert tensor can contain 256 expert matrices. The 78 arrays with byte differences all lie in trunk blocks 8 through 33. Shapes use GGUF dimension order. File spans include alignment padding. <a href="tensor-atlas.json">Download all rows as JSON</a> · <a href="../Qwen4-backend-study/weight-audit.json">Check the stock comparison</a></p>
    <form id="controls"><label>Search<input type="search" id="query" placeholder="Name, operation or encoding"></label><label>Subsystem<select id="module"><option value="">All subsystems</option></select></label><label>Layer<select id="layer"><option value="">All layers</option><option value="global">Global tensors</option></select></label><label>Stock comparison<select id="statusFilter"><option value="">All tensors</option><option value="changed">Changed tensors</option><option value="same">Matching tensors</option></select></label><button type="reset">Clear filters</button></form>
    <nav><span id="status" aria-live="polite"></span><button id="prev">Previous</button><button id="next">Next</button></nav>
    <div class="table"><table><thead><tr><th>Tensor</th><th>Shape and encoding</th><th>Stock comparison</th><th>Operation</th><th>Source</th></tr></thead><tbody id="rows"></tbody></table></div><script type="application/json" id="dataset">__DATA__</script><script>
    const all=JSON.parse(document.getElementById('dataset').textContent),el=id=>document.getElementById(id),size=40;let page=0;
    function option(parent,value,label){const x=document.createElement('option');x.value=value;x.textContent=label;el(parent).append(x)}
    [...new Set(all.map(r=>r.subsystem))].sort().forEach(v=>option('module',v,v));for(let i=0;i<=40;i++)option('layer',String(i),i===40?'40 · draft block':String(i));
    function render(){let q=el('query').value.trim().toLowerCase(),g=el('module').value,l=el('layer').value,s=el('statusFilter').value;
    const selected=all.filter(r=>(!q||(r.name+' '+r.role+' '+r.subsystem+' '+r.encoding).toLowerCase().includes(q))&&(!g||r.subsystem===g)&&(!l||String(r.layer??'global')===l)&&(!s||(s==='changed')===r.differs_from_stock));
    const pages=Math.max(1,Math.ceil(selected.length/size));page=Math.max(0,Math.min(page,pages-1));el('rows').replaceChildren();
    selected.slice(page*size,(page+1)*size).forEach(r=>{const row=document.createElement('tr');const cells=[r.name,r.shape_gguf.join(' × '),r.differs_from_stock?'Changed':'Matches',r.role];for(const text of cells){let td=document.createElement('td');td.textContent=text;row.append(td)}
    const sm=document.createElement('small');sm.textContent=r.encoding+' · '+(r.byte_span_including_padding/1048576).toLocaleString(undefined,{maximumFractionDigits:2})+' MiB';row.children[1].append(sm);
    if(r.differs_from_stock){const delta=document.createElement('small');delta.textContent=(100*r.different_quantized_bytes/r.byte_span_including_padding).toFixed(1)+'% of stored bytes differ';row.children[2].append(delta)}
    const td=document.createElement('td'),a=document.createElement('a');a.href=r.implementation;a.textContent='Implementation';td.append(a);row.append(td);el('rows').append(row)});
    el('status').textContent=selected.length?('Showing '+(page*size+1)+'–'+Math.min((page+1)*size,selected.length)+' of '+selected.length+' matching tensors'):'No matching tensors';el('prev').disabled=page===0;el('next').disabled=page+1>=pages;}
    el('controls').addEventListener('input',()=>{page=0;render()});el('controls').addEventListener('reset',()=>setTimeout(()=>{page=0;render()},0));el('controls').addEventListener('submit',e=>e.preventDefault());el('prev').onclick=()=>{page--;render()};el('next').onclick=()=>{page++;render()};render();</script></body></html>"""
    graph="""<section aria-labelledby="graph-title"><h2 id="graph-title">Follow a token through the model</h2><p>Token embeddings enter 40 target blocks, with the n-gram table contributing at block 1. Each block applies its sequence mixer, then combines the outputs of eight selected experts and a shared expert. Residual streams carry the updates onward. The final readout scores vocabulary tokens. A separate draft block proposes tokens for the target model to verify.</p><details><summary>How to read one expert layer</summary><p>For a fixed hidden vector, <code>ffn_gate_inp.weight</code> scores 256 candidate experts. Eight are selected. Inside each selected expert, the activated gate projection multiplies the up-projection feature by feature. <code>ffn_down_exps.weight</code> projects that result back to model width. The layer combines expert outputs using the current router coefficients, and adds its shared branch.</p><p>The router matrix can remain byte-identical while selecting different experts on different hidden vectors. An edit to an output projection can change the vector reaching the next block and thereby change routing downstream. This is why the array name establishes its operation, while a claim about a particular skill requires a controlled intervention.</p></details><p>Choose a block to filter the table. R marks a recurrent mixer, A marks attention with a sparse indexer, and D marks the draft block. An underline marks blocks containing edited tensors.</p><div id="block-map" aria-label="Filter by model block"></div></section>"""
    template=template.replace('<form id="controls">',graph+'<form id="controls">').replace("</style>","h2{font-size:1.24rem;margin:22px 0 4px}#block-map{display:grid;grid-template-columns:repeat(auto-fit,minmax(52px,1fr));gap:5px;margin:8px 0 18px}#block-map button{font-size:.86rem;padding:6px 2px;border:1px solid #acc0bb;background:#e6efec}#block-map button.attn{background:#e5edf6}#block-map button.draft{background:#f3e8d8}#block-map button.touched{border-bottom:3px solid #a7502e}#block-map button[aria-pressed=true]{outline:2px solid #135d54}section p{margin:7px 0}</style>")
    template=template.replace("function render(){","""for(let i=0;i<=40;i++){let block=all.filter(r=>r.layer===i),type=i===40?'D':block.some(r=>r.storage_family==='ssm_out.weight')?'R':'A';let b=document.createElement('button');b.type='button';b.textContent=i+' · '+type;b.dataset.layer=String(i);b.className=(type==='A'?'attn ':type==='D'?'draft ':'')+(block.some(r=>r.differs_from_stock)?'touched':'');b.setAttribute('aria-label','Filter block '+i+', '+(type==='R'?'recurrent':type==='A'?'attention':'draft'));b.onclick=()=>{el('layer').value=String(i);page=0;render()};el('block-map').append(b)}
    function render(){document.querySelectorAll('#block-map button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.layer===el('layer').value)));""")
    if (OUT/"routing-at-fork.html").is_file():
        template=template.replace("Check the stock comparison</a>","Check the stock comparison</a> · <a href='routing-at-fork.html'>See which experts ran at the measured fork</a>")
        template=template.replace("row.children[1].append(sm);","row.children[1].append(sm);if(r.layer!==null && r.layer<40 && (r.subsystem==='Routed expert MLP'||r.storage_family==='ffn_gate_inp.weight')){const note=document.createElement('small'),link=document.createElement('a');link.href='routing-at-fork.html#layer-'+r.layer;link.textContent='Observed expert routes at this layer';note.append(link);row.children[3].append(note);}")
    (OUT/"tensor-atlas.html").write_text(template.replace("__DATA__",json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("</",r"<\/")),encoding="utf-8")
    print(f"Mapped {len(data)} tensors in {len(catalog())} naming patterns. Edited family counts:",dict(Counter(r["experimental_family"] for r in data if r["differs_from_stock"])),flush=True)
if __name__=="__main__":publish()
