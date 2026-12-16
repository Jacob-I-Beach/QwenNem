"""Selective review. The installed model and the earlier experiments are read-only dependencies."""
from pathlib import Path
import sys,os,random,tempfile,subprocess,copy,html
H=Path(__file__).resolve().parent
PRIOR=H.parent/'qop24'
sys.path.insert(0,str(PRIOR))
from base24 import ROOT,O,APP,read,save,sha,now,digest,enc,freeze,shutil,re,json,DOCS,datetime,time,stable,md,collections,math,statistics,itertools,csv,io
OUT=O/'Qwen4-selective-assessment'
LAST=O/'Qwen4-live-assessment'
W=H/'active'
R=H/'records'
ARMS='NECS'
NAMES=dict(N='Ordinary continuation',E='Immediate independent review',C='Selective reminder',S='Selective independent review')
