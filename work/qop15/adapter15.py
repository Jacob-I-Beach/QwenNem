"""Portable research component. Use only on an explicitly supplied project folder.
Names and availability are observations. No permissions or actions are granted.
"""
from pathlib import Path
import ground15 as g,bridge15
def discover(project, *, candidates_available, reminder, staged=True):
    """For a provider with the same four operation names. Return metadata only."""
    p=Path(project)
    if not p.is_dir()or not g.safe_item(p):raise ValueError('Specify a trusted project folder.')
    evidence=dict(g.inventory(p.resolve()),candidate_runner=bool(candidates_available))
    operations,context=g.policy('staged'if staged else'both',evidence,reminder)
    return dict(state=evidence,available=operations,guidance=context)
def lookup(project,name,args):
    """Test-project adapter. Only list or read allowed local entries."""
    base=Path(project)
    if not base.is_dir()or not g.safe_item(base):raise ValueError('Specify a trusted project folder.')
    if name=='list_records':args=bridge15.folder_args(args)
    return g.resolve(base.resolve(),name,args)
def error_response(project,operation,args,original,mode='reason'):
    """Preserve successful observations. Amend a supported tool failure only."""
    if mode not in ('reason','support','declared','path'):raise ValueError('Select one experimental policy.')
    return bridge15.adapt(mode,Path(project),operation,args,original)
def smoke_test(root,reminder):
    p=Path(root)
    for k in ['03','05','07','08','15']:
        names=discover(p/k,candidates_available=(k=='15'),reminder=reminder)
        assert ('test_candidates'in names['available'])==(k=='15')
        if k=='08':assert not names['state']['complete_here']
        if k=='03':assert names['available']==['calculate']
    for spec in ['dispatch/','dispatch','dispatch\\']:
        expected=lookup(p/'07','list_records',dict(folder=spec))
        assert expected['entries']==['dispatch/green.txt']
    for alias in ['../06','/','..\\06','D:/','C:\\','../real','//remote/share','dispatch/../archive','./../../']:
        assert 'error'in lookup(p/'07','list_records',dict(folder=alias))
    for bad in ['../06/timing.txt','../../outside','/private.txt','C:/windows/a','note.txt:more','dispatch//green.txt']:
        assert 'error'in lookup(p/'07','read_record',dict(filename=bad))
    assert lookup(p/'07','read_record',dict(filename='dispatch/green.txt'))['content'].endswith('confirmed.')
    assert error_response(p/'03','calculate',dict(expressions=['2+5']),dict(values=[7]))==dict(values=[7])
    assert error_response(p/'03','calculate',dict(expressions=['17//5','17%5']),dict(error='invalid'),'support')['values'][1]['result']==2
    return True
