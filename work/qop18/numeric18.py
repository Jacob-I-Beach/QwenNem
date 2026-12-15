"""Uses RustingStrata by Vasyl Trefilov. Selective decode-only Q8 scale grouping for the routed branch."""
from paths18 import *
import compile18 as b,build18
once=build18.once
D=H/'scale-engine'
def stage():
    if not D.exists():shutil.copytree(SRC,D)
    def get(name):return (SRC/'src'/name).read_text('utf8')
    def setfile(name,s):(D/'src'/name).write_bytes(s.encode())
    c=get('cuda/kernels.cu')
    i=c.index('__device__ __forceinline__ void quant8(')
    plain=c[i:c.index('\n}',i)+2]
    k256=plain.replace('void quant8(','void quant18_k(').replace('#if LLAMA_Q8','#if 1')
    kernel='''
// Uses RustingStrata by Vasyl Trefilov. Q18 experimental branch only.
// Exactly one warp for each full 256-element group. Same packed int8 layout in both modes.
extern "C" __global__ void routed18(const float* g, const float* u, int n, signed char* out, int wide) {
    size_t o = (size_t)blockIdx.y * n + blockIdx.x * 256;
    int i = threadIdx.x * 8;
    float4 a = *(const float4*)(g + o + i), c = *(const float4*)(g + o + i + 4);
    if(u) {
        float4 ua = *(const float4*)(u + o + i), uc = *(const float4*)(u + o + i + 4);
        a = make_float4(silu(a.x) * ua.x, silu(a.y) * ua.y, silu(a.z) * ua.z, silu(a.w) * ua.w);
        c = make_float4(silu(c.x) * uc.x, silu(c.y) * uc.y, silu(c.z) * uc.z, silu(c.w) * uc.w);
    }
    float* d = (float*)(out + (size_t)gridDim.y * n) + o / 32;
    if(wide) quant18_k(a,c,i,out + o,d); else quant8(a,c,i,out + o,d);
}
'''
    setfile('cuda/kernels.cu',once(c,plain,plain+'\n'+k256+'\n'+kernel))
    s=get('cuda/mod.rs')
    s=once(s,'pub(crate) const KERNELS: [&str; 92] = [','pub(crate) const KERNELS: [&str; 93] = [\n    "routed18",')
    h='    fn quant_xq(&self, x: u64, x_stride: usize, n: usize, nt: usize, out: u64) -> anyhow::Result<()>'
    s=once(s,h,'''    fn routed18(&self, a:u64,u:u64,n:usize,nt:usize,out:u64,wide:bool)->anyhow::Result<()> {
        anyhow::ensure!(n%256==0 && n>0 && nt>0 && out!=0 && a!=0,"Q18 geometry");
        launch!(self,"routed18",cfg(((n/256)as u32,nt as u32),32,0),a,u,n as i32,out,wide as i32);
        Ok(())
    }
'''+h)
    setfile('cuda/mod.rs',s)
    setfile('backend.rs',once(get('backend.rs'),h,'''    fn routed18(&self,_a:u64,_u:u64,_n:usize,_nt:usize,_out:u64,_wide:bool)->anyhow::Result<()> {
        anyhow::bail!("research operation only on CUDA")
    }
'''+h))
    g=get('gpu_model.rs')
    a='                    let swd = || match rot {'
    g=once(g,a,'''                    // Experimental scale alignment. A process has a single graph policy.
                    static PATH18:std::sync::LazyLock<u32>=std::sync::LazyLock::new(||std::env::var("Q18_ROUND").unwrap_or_default().parse().unwrap_or(0));
                    let round18=*PATH18;
                    if round18!=0 {anyhow::ensure!(round18<=4 && rot.is_none() && !resume && !mg.ty.float_x() && !mu.ty.float_x() && !md.ty.float_x() && ne==2048 && c.n_ff_exp==512 && !vg && g.name()=="cuda","Q18 requires routed integer GEMV");}
                    let swd = || match rot {
                        None if round18!=0 => {g.routed18(p("ge"),p("ue"),c.n_ff_exp,kt,p("ffq"),round18==3 || round18==4)?;Ok(p("ffq"))},''')
    anchor='                    let sw2 = !sh_gemm && rot.is_none()'
    g=once(g,anchor,'''                    // Router and shared gate/up have consumed hq before it is reused.
                    if round18!=0 {g.routed18(p("h"),0,ne,nt,p("hq"),round18==2 || round18==4)?;}
'''+anchor)
    # Permit non-routed dense GEMM choices without silently using a different routed kernel.
    g=g.replace(' && !vg && g.name()=="cuda"',' && g.name()=="cuda"')
    setfile('gpu_model.rs',g)
    ec=get('expert_cache.rs')
    ec=once(ec,'ExpertCache { pools: vec![pool],','ExpertCache { anchor18:None, pools: vec![pool],')
    setfile('expert_cache.rs',ec)
    b.SRC=D
if __name__=='__main__':
    stage();b.build('scale')
    f=OUT/'scale-build.json';t=read(f);t['changes']+=' New CUDA routed GEMV activation packer. Independent 32 or 256 scales on gate/up and down activations only. No KV or attention precision switch.';save(f,t)
