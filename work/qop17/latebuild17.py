"""Second measurement-only build, same archive. Resolve neighboring state and mixer transfers."""
from paths17 import *
import compile17 as c,build17
def build():
    base=SRC/'src'
    c.SRC=H/'late-engine';c.extract()
    for n in ['main.rs','run17.rs','gpu_model.rs']:
        s=(base/n).read_text(encoding='utf8')
        if n=='gpu_model.rs':
            s=build17.once(s,'DEPTH17:[usize;12]=[8,16,20,22,23,24,25,26,28,32,36,39]','DEPTH17:[usize;14]=[23,24,28,29,30,31,32,33,34,35,36,37,38,39]')
            s=build17.once(s,'op<=7 && (op<=1 || DEPTH17.contains(&il))','op<=9 && (op<=1 || DEPTH17.contains(&il)) && (op<8 || il>=29)')
            s=build17.once(s,'if op==0 || (op>1 && target!=il){return Ok(())}', '''let other=(op==8 && il+1==target)||(op==9 && il==24);
        if op==0 || (op>1 && target!=il && !other){return Ok(())}''')
            s=build17.once(s,'7=>key=="shy",_=>false','''7=>key=="shy",
                    8|9=>if other{key=="x"||key=="mo"||key=="inj"}else{key=="mix"},
                    _=>false''')
        (c.SRC/'src'/n).write_bytes(s.encode())
    c.build('late')
    m=read(OUT/'late-build.json')
    m['changes']='Finer 28–39 interval and crossed previous-state and next-mixer recombination, isolated single-token job, no change to installed software.'
    save(OUT/'late-build.json',m)
if __name__=='__main__':build()
