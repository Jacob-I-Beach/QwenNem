"""R4. Prior studies are read-only inputs."""
from pathlib import Path
import sys,os,hashlib,re,collections,statistics,itertools,math,time,shutil,tempfile,json,datetime,contextlib,random,subprocess
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parent;O=ROOT/'outputs';PRE=P/'qop27'
OUT=O/'Qwen4-student-r4';OLD=O/'Qwen4-student-r3';RUN=H/'runs';WEIGHTS=H/'weights';APP=O/'Qwen4-local'
sys.path.insert(0,str(PRE))
import base27
from base27 import read,save,freeze,sha,digest,enc,md,now,vertex,native,aux,IDX,PIN,HF,base26
TAGS=['original','r3','r4']
def checkpoint(k):return (WEIGHTS if k.startswith((vertex(36),vertex(37))) else base27.WEIGHTS)/(k+'.bf16')
