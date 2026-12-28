"""Use the verified training programs after a prefit Python name collision."""
import pipeline,native
from local import *
pipeline.guard()
native.check()
if len(sys.argv)==1:
    log('Starting corrected import')
    with (ROOT/'fit-entry.log').open('wb')as fp:
        subprocess.run([pipeline.run311(),'-X','utf8','-u','-B','fit_entry.py'],stdout=fp,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    log('Fit complete')
pipeline.launch(2)
