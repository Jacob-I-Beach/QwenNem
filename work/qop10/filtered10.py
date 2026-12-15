"""Temporary network constraint for repeat questions. The installed application never uses this adapter."""
import sys
from pathlib import Path
sys.path.insert(0,sys.argv[1]);sys.path.insert(1,str(Path(__file__).resolve().parent))
import trial10
from base10 import *
from service10 import Public,DOC
import types
original=trial10.online8.public_sources
limited=Public({'mode':'python'} if sys.argv[2]=='python' else {})
trial10.online8.public_sources=types.SimpleNamespace(public_url=original.public_url,clean_query=original.clean_query,read=limited.read,search=limited.search)
trial10.main()
