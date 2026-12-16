"""R2 local native adaptation. All captures are disposable synthetic sessions."""
from pathlib import Path
import os,sys,subprocess,shutil,datetime,json,hashlib,math,collections,statistics,time
H=Path(__file__).resolve().parent
P=H.parent;ROOT=P.parent;O=ROOT/'outputs';OUT=O/'Qwen4-student-r2'
WORK=H/'runs';APP=O/'Qwen4-local';EXE=H/'r2.exe'
sys.path[0:0]=[str(P/'qop19'),str(P/'qop16')]
from paths19 import read,freeze,sha,enc,digest,save,now
IDX={x['name']:x for x in read(O/'Qwen4-divergence-study/tensor-atlas.json')['rows']}
BLOCKS=[11,15,19,23,24,27,30,31,34,35,38,39]
def shared(i):return f'blk.{i}.ffn_down_shexp.weight'
def mixer(i):
    a=f'blk.{i}.attn_output.weight'
    return a if a in IDX else f'blk.{i}.ssm_out.weight'
def targets():return [f(i)for i in BLOCKS for f in (mixer,shared)]
def load(p):return [json.loads(l)for l in p.read_bytes().splitlines()if l]
def md(p,s):p.write_bytes((s.strip()+'\n').encode())
