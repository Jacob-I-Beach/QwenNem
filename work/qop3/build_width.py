"""Single-device, research-only 8 / 12 / 16 active experts. Uses RustingStrata by Vasyl Trefilov."""
from pathlib import Path
import os,sys,shutil,zipfile,json,difflib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];PREV=ROOT/'work/qop2'
sys.path.insert(0,str(PREV))
import build as b
ENGINE=HERE/'engine'
OUT=ROOT/'outputs/Qwen4-routing-observer/width-pilot'
def prep():
    assert json.loads((PREV/'runs/primary/parity-0.json').read_text())['valid']
    assert json.loads((PREV/'runs/draft-restart/parity-1.json').read_text())['valid']
    OUT.mkdir(exist_ok=True,parents=True)
    if not ENGINE.exists():shutil.copytree(PREV/'engine',ENGINE)
    before=PREV/'engine/src';after=ENGINE/'src'
    def get(f):return (before/f).read_text(encoding='utf8')
    def write(f,s):(after/f).write_bytes(s.encode())
    src=get('config.rs')
    src=b.once(src,'        let c = ModelConfig {\n            n_layer,','''        let mut research_width=opt("expert_used_count");
        if let Ok(chosen)=std::env::var("LOCAL_RESEARCH_WIDTH") {
            let count=chosen.parse::<usize>()?;
            anyhow::ensure!(matches!(count,8|12|16) && n_layer==40 && n_expert==256 && n_embd==2048 && research_width==8 && f("expert_weights_scale").unwrap_or(0.0)==0.0, "experimental width outside tested shape");
            research_width=count;
        }
        let c = ModelConfig {
            n_layer,''')
    write('config.rs',b.once(src,'            n_expert_used: opt("expert_used_count"),','            n_expert_used: research_width,'))
    src=get('observer.rs').replace('&& k==8 &&','&& matches!(k,8|12|16) &&')
    src=b.once(src,'"mtp":mtp,"sigmoid":sigmoid,','''"mtp":mtp,"sigmoid":sigmoid,
          "k":std::env::var("LOCAL_RESEARCH_WIDTH")?.parse::<usize>()?,
          "native_reference":std::env::var_os("LOCAL_RESEARCH_NATIVE_NORM").is_some(),''')
    write('observer.rs',src)
    src=get('gpu_model.rs');assert src.count('c.n_expert_used==8')==2
    write('gpu_model.rs',src.replace('c.n_expert_used==8','matches!(c.n_expert_used,8|12|16)'))
    src=get('cuda/mod.rs')
    for name in ('router_topk','moe_route'):
        ln,=[s for s in src.splitlines()if 'launch!(self, "'+name+'",' in s]
        assert ln.endswith(');')
        new='''        // Both the prefill and decode CUDA routes use the same denominator policy.
        let denominator = if std::env::var_os("LOCAL_RESEARCH_NATIVE_NORM").is_some(){8i32}else{k as i32};
        anyhow::ensure!(denominator>0 && denominator <= k as i32 && n==256 && matches!(k,8|12|16) && !sigmoid,"unsupported width");
'''+ln[:-2]+', denominator);'
        src=b.once(src,ln,new)
    write('cuda/mod.rs',src)
    cu=get('cuda/kernels.cu')
    for start in ('__device__ void topk_warp(', 'extern "C" __global__ void router_topk(', 'extern "C" __global__ void moe_route('):
        loc=cu.index(start);p=cu.index(') {',loc);assert p-loc<510
        cu=cu[:p]+', int denominator'+cu[p:]
    calls=[ln for ln in cu.splitlines() if 'topk_warp(' in ln and '__device__' not in ln]
    assert len(calls)==2
    for ln in calls:
        assert ln.endswith('sigmoid);')
        cu=b.once(cu,ln,ln[:-2]+', denominator);')
    cu=b.once(cu,'        sum += bv;','''        // Keep the top-k identities. Use either the selected sum or the training-time top-8 sum.
        if (j < denominator) sum += bv;''')
    write('cuda/kernels.cu',cu)
    patch=[]
    with zipfile.ZipFile(PREV/'base.zip') as z:
        for f in ('config.rs','observer.rs','lib.rs','gpu_model.rs','main.rs','cuda/mod.rs','cuda/kernels.cu'):
            old=z.read('src/'+f).decode().replace('\r\n','\n') if 'src/'+f in z.namelist() else ''
            new=(after/f).read_text(encoding='utf8')
            patch.extend(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/src/'+f if old else '/dev/null',tofile='b/src/'+f))
    (OUT/'width.patch').write_bytes(''.join(patch).encode())
    shutil.copyfile(ENGINE/'LICENSE.md',OUT/'LICENSE.md')
def compile_new():
    # Same offline compiler build recipe as the read-only instrument. Separate outputs.
    text=(PREV/'build.py').read_text(encoding='utf8')
    lines=text[text.index('def build():'):text.index("if __name__=='__main__':")]
    lines=lines.replace("HERE/'observer.exe'","HERE/'width.exe'").replace("OUT/'observer.patch'","OUT/'width.patch'").replace("HERE/'base.zip'","PREV/'base.zip'").replace('Building pinned observer','Building research routing variants')
    lines=lines.replace('Read-only copying of pre-normalization router scores into a private buffer. Optional numeric observations for single-device greedy decode. No model choice or compiled CUDA source edits.', 'Controlled Qwen4 routed count and separate reference denominator in CUDA. Optional read-only measurement. Single-device CUDA research only. No changes to model files.')
    header='from pathlib import Path\nimport shutil,os,subprocess,sys,hashlib,json\nHERE=Path(__file__).resolve().parent\nROOT=HERE.parents[1]\nPREV=ROOT/"work/qop2"\nsys.path.insert(0,str(PREV))\nfrom build import REV,BUILD,save,sha\nOUT=ROOT/"outputs/Qwen4-routing-observer/width-pilot"\nENGINE=HERE/"engine"\n'
    p=HERE/'compile_width.py';p.write_text(header+lines+"\nif __name__=='__main__':build()\n",encoding='utf8')
    b.subprocess.run([sys.executable,'-B','-X','utf8',str(p)],check=True)
if __name__=='__main__':prep();compile_new()
