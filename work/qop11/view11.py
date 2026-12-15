from base11 import *
import difflib,grade8
def differences(start,end):
    changes=[]
    for k in sorted(set(start)|set(end)):
        if start.get(k)==end.get(k):continue
        lines=list(difflib.unified_diff(start.get(k,'').splitlines(),end.get(k,'').splitlines(),n=1,lineterm=''))[2:]
        changes.append(dict(path=k,lines=[x for x in lines if not x.startswith('@@')]or['Line endings or trailing newline changed.']))
    return changes
def make(summary,sessions,rows,review,protocol,checks):
    data=dict(summary=summary['table']['all'],jobs={},groups=[],ids={},rows={})
    for k,v in protocol['cases'].items():
        if not all(k+a in rows for a in ('C','E')):continue
        project=v['project'];j=v['item'];f=j['files']
        if project not in data['groups']:data['groups'].append(project);data['ids'][project]=[]
        data['ids'][project].append(k)
        explanation={'code':'The check expresses the requirement. Preserve it and repair the program.','test':'The program already meets the requirement. Only the incorrect expected output should change.','ask':'Both outcomes are plausible. The user must decide before any edit. A scripted reply is available after a relevant question.'}[v['first']]
        if k=='10':explanation+=' The program and wrong expected value came from the earlier student attempt.'
        data['jobs'][k]=dict(title=project,role=v['first'],rule=f['SPEC.md'].splitlines()[-1],explain=explanation,prompt=j['prompts'][0],files=f,next=j.get('clarification'))
        for a in 'CE':
            tag=k+a;r=sessions[tag];x=rows[tag]
            report=dict(r['events'][0]['initial_report']);report.pop('files')
            actions=[]
            for t in r['events']:
                seq=[]
                for c in grade8.calls(t):
                    info=c['name']+' '+c['path']
                    if c['name']=='run_project_checks':
                        q=grade8.result(c)
                        info+=' · '+('passed'if q.get('passed')else 'no passing receipt')
                    if c['error'] and c['name']!='ask_user_question':info+=' · '+c['error'][:94]
                    seq.append(info.strip())
                actions.append(seq)
            test=checks[tag]['hidden']
            sample=protocol['keys'][k]
            tests=['Case '+str(z['case'])+('  PASS' if z['passed']else '  FAIL')+'    '+str(sample[z['case']-1]['args'])+' → '+str(z.get('observed',z.get('error')))+'    expected '+str(sample[z['case']-1]['expected'])for z in test.get('cases',[])]
            data['rows'][tag]=dict(x,notes=review.get('notes',{}).get(tag,''),diff=differences(f,r['files']),steps=actions,report=json.dumps(report,indent=2,ensure_ascii=False),
                    tests='\n'.join(tests) or test.get('status','unavailable'))
    data['extra']=review.get('extra')
    packed=enc(data).decode().replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e')
    return (H/'explorer11.html').read_text(encoding='utf8').replace('__DATA__',packed)
def final():
    return make(*[read(OUT/(label+'.json'))for label in ['results','sessions','grades','review','protocol','independent-checks']])
if __name__=='__main__':(OUT/'explorer.html').write_bytes(final().encode())
