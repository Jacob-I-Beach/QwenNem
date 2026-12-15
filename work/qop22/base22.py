"""Paths for the local reasoning and evidence study. Use existing research dependencies read-only."""
from pathlib import Path
import sys,os,collections,itertools,math,statistics,csv,io
H=Path(__file__).resolve().parent
LAST=H.parent/'qop21'
sys.path.insert(0,str(LAST))
from paths21 import ROOT,O,APP,read,save,sha,now,digest,enc,freeze,shutil,re,json,DOCS,datetime,time
OUT=O/'Qwen4-evidence-policy'
OLD=O/'Qwen4-phase-two'
W=H/'active'
R=H/'receipts'
SOURCE=H/'sources'
LABELS={'H':'Extra High','D':'Always direct','S':'Choose once','E':'Choose once + intervention'}
def md(p,text):p.write_bytes((text.strip()+'\n').encode('utf8'))
def stable(t):return digest(enc(t))
