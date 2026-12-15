"""Live reviewer study on the original Windows research host."""
from pathlib import Path
import sys,copy,random,subprocess,tempfile
H=Path(__file__).resolve().parent
LAST=H.parent/'qop22'
sys.path.insert(0,str(LAST))
from base22 import ROOT,O,APP,read,save,sha,now,digest,enc,freeze,shutil,re,json,DOCS,datetime,time,stable,md,collections,math,statistics,itertools,csv,io
OUT=O/'Qwen4-live-assessment'
OLD=O/'Qwen4-evidence-policy'
W=H/'active'
R=H/'records'
ARMS='NFI'
NAMES=dict(N='Normal continuation',F='Full history review',I='Independent evidence review')
