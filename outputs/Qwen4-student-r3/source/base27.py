"""Student R3, local development and transfer. Preserve the daily checkpoint."""
from pathlib import Path
import os,sys,json,hashlib,math,time,shutil,random,datetime,statistics,collections,struct,re,subprocess,tempfile
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parent
O=ROOT/'outputs';OUT=O/'Qwen4-student-r3';OLD=O/'Qwen4-student-r2';APP=O/'Qwen4-local'
RUN=H/'runs';WEIGHTS=H/'weights';PRE=P/'qop26'
sys.path.insert(0,str(PRE))
import base26
from base26 import IDX,read,save,freeze,now,md,sha,digest,enc
HF='Qwen/Qwen4-35B-A3B'
PIN='c93e56b88723044caa5fb44d752795e41f7a0cc8'
def vertex(l):return f'model.language_model.layers.{l}.'
def native(l,key):return f'blk.{l}.{key}.weight'
def aux():
    sys.path[:0]=[str(H/'cuda'),str(PRE/'auxiliary')]
