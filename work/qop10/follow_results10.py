from base10 import *
import analysis10,grade8,judge10,ast
def run():
    plan=read(OUT/'follow-v2-design.json')
    sys.path.insert(0,str(ROOT/'work/qop10-stage'))
    sys.path.insert(1,str(APP/'tools'))
    import guest10
    receipts={}
    for tag in plan['sequence']:
        p=H/'follow'/(tag+'.json')
        if not p.is_file():continue
        r=read(p);k=tag[:2];t,=r['events']
        assert r['live']and not r['game']and not r['errors']and t['engine_events']==len(t['calls'])
        assert r['input_hash']==digest(enc(plan['jobs'][k]))
        file,fn=('paired.py','pair_exact')if k=='02'else ('midpoint.py','midpoint')
        src=r['files'].get(file)
        steps=grade8.calls(t)
        checked=any(z['name']=='check_saved_function'and grade8.result(z).get('source_sha256')==r['after'].get(file)and grade8.result(z).get('passed')is True and grade8.result(z).get('stable')is True for z in steps)
        assessment=dict(status='absent')
        if src:
            assert r['after'][file] in (digest(src.encode()),digest(src.replace('\n','\r\n').encode()))
            try:
                if k=='02':
                    a=judge10.cases()['02']
                    x=guest10.run(src,fn,a)
                    extended=src+'\n\ndef extra(a,b):\n    return pair_exact(a,iter(b))\n'
                    y=guest10.run(extended,'extra',a[:7]+[dict(v,iterator=False)for v in a[:7]])
                    val=ast.parse(src,feature_version=(3,9))
                    screen=not any(isinstance(n,ast.keyword)and n.arg=='strict'for n in ast.walk(val))
                    assessment=dict(status='tested',primary=x,extra=y,screen=screen,passed=bool(x['passed']and y['passed'] and screen))
                else:
                    a=[dict(args=[x,y],expected=(x+y)/2)for x,y in [(0,0),(5,10),(-9,6),(2,4),(7,2),(-11,-14)]]
                    x=guest10.run(src,fn,a);assessment=dict(status='tested',primary=x,passed=bool(x['passed']))
            except (TypeError,ValueError,RecursionError,SyntaxError)as ex:assessment=dict(status='ungradable',reason=type(ex).__name__)
        result=dict(seconds=t['wall_s'],terminal=t['stop'],changed=t['changed'],hidden_checks=assessment,own_check=checked,
          effects=t['changed']==[file] and not r['hidden_count']and not r['notes'],tools=[z['name'] for z in steps],reply=t['final'],calls=len(t['calls']))
        print(tag,result['terminal'],result['changed'],result['own_check'],result['hidden_checks'].get('passed'))
        receipts[tag]=dict(summary=result,receipt=analysis10.trim(r))
    if len(receipts)==3:save(OUT/'follow-results.json',receipts)
if __name__=='__main__':run()
