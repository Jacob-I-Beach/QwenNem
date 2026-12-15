"""Human-authored type/evidence metadata. No expected values in this file."""
from selector import Contract
MANUAL={
'01':Contract('integer'),'02':Contract('pipe2'),'03':Contract('array3'),'04':Contract('fraction'),
'05':Contract('clock'),'06':Contract('csv3'),'07':Contract(),'08':Contract(),'09':Contract(),'10':Contract(),
'11':Contract('code-int'),'12':Contract(),'13':Contract('pipe2','routes.csv','read'),
'14':Contract('array2','soil.txt','read'),'15':Contract('pipe2','market.ini','write'),
'16':Contract(),'17':Contract(),'18':Contract('csv2')}
def group(p):
    return ('N' if p.operation=='none' else 'W' if p.operation=='write' else 'R')+' '+p.kind
