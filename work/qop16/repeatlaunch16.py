"""Restore-on-exit measurements. Retry transient Windows rename errors on new records only."""
from paths16 import *
import repeat16,resume16
if __name__=='__main__':
    assert (OUT/'fixed-recovery.json').exists()
    repeat16.save=resume16.reliable
    repeat16.run()
