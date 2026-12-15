from base8 import *
import sys,tempfile,shutil,sqlite3
import revision8 as version
from bank8 import LIVE,PYDOC
from sources8 import *
def checks():
    counts={}
    with tempfile.TemporaryDirectory()as tmp:
        root=Path(tmp);db=root/'check.db';p=root/'t.ini'
        def fire(kind,name='',args=None,output='',prompt='1',ticket='A',msg='Update the item.'):
            ev=dict(session_id='TEST',prompt_id=prompt,cwd=str(root),hook_event_name=kind,tool_name=name,
                  tool_input=dict(args or {},file_path=str(p)),tool_response=dict(llmContent=output),tool_use_id=ticket,submitted_prompt=msg)
            return version.rev(ev,db,root)
        for i in range(20):
            orig=f'x={i}\ny=5\n';updated=f'x={100+i}\ny=5\n'
            forward=dict(old_string=f'x={i}',new_string=f'x={i+100}')
            inverse=dict(old_string=f'x={i+100}',new_string=f'x={i}')
            p.write_bytes(orig.encode())
            fire('UserPromptSubmit')
            fire('PostToolUse','read_file',output=orig)
            p.write_bytes(orig.replace('y=5','y=8').encode())
            assert fire('PreToolUse','edit',forward)
            fire('PostToolUse','read_file',output=p.read_text())
            assert not fire('PreToolUse','edit',forward)
            p.write_bytes(updated.replace('y=5','y=8').encode())
            fire('PostToolUse','edit',forward,'saved')
            fire('UserPromptSubmit',prompt='2',msg='Undo your edit.')
            p.write_bytes(updated.replace('y=5','y=9').encode())
            assert fire('PreToolUse','edit',inverse,prompt='2')
            fire('PostToolUse','read_file',output=p.read_text(),prompt='2')
            assert not fire('PreToolUse','edit',inverse,prompt='2')
            assert fire('PreToolUse','write_file',dict(content=orig),prompt='2')
            p.write_bytes(f'x=900\ny=9\n'.encode())
            fire('PostToolUse','read_file',output=p.read_text(),prompt='2')
            assert fire('PreToolUse','edit',dict(old_string='x=900',new_string=f'x={i}'),prompt='2')
        counts['edit_assertions']=120
        class Host:
            calls=0
            def search(self,*args):
                self.calls+=1
                if self.mode=='fail':raise OSError()
                if self.mode=='empty':return {'status':'no_results','results':[]}
                if self.mode=='warning':return {'status':'no_results','results':[],'warnings':['test unavailable']}
                return {'status':'found','results':[{'url':LIVE}]}
            def read(self,url,focus):
                self.calls+=1
                if self.mode=='fail':raise OSError()
                if self.mode=='gone':raise ValueError('Public source returned HTTP 503.')
                return dict(status='passages',title='Mars',passages=['The test record covers the Mars orbit.'],url=LIVE,retrieved_utc='2026-01-02T00:00:00Z')
        l=Library(root/'test.sqlite3');h=Host()
        def router(mode):
            h.mode=mode;return Router(l,h)
        a={'url':LIVE,'focus':'Mars orbit'}
        b={'query':'Mars orbit'}
        assert router('good').lookup('read_source',a)['live_verified']
        assert router('empty').lookup('search_sources',b)['availability']=='online_no_match'
        assert router('warning').lookup('search_sources',b)['status']=='snapshot'
        r=router('fail')
        assert r.lookup('read_source',a)['status']=='snapshot'
        n=h.calls
        assert r.lookup('read_source',a)['availability']=='recent_route_failure'and n==h.calls
        assert router('good').lookup('search_sources',dict(b,offline_only=True))['status']=='snapshot'and n==h.calls
        assert router('fail').lookup('search_sources',dict(query='ZULU8742'))['status']=='no_snapshot'
        assert router('gone').lookup('read_source',a)['availability']=='source_http_error'
        assert router('fail').lookup('read_source',dict(url=PYDOC,focus='Mars'))['status']=='no_snapshot'
        assert not l.add('https://private.example.test/','Title','Secret','date')
        assert not l.add(LIVE+'?name=sample','Title','Secret','date')
        assert router('good').lookup('search_sources',b)['origin']=='online_search'
        counts['retrieval_assertions']=12
    return counts
def lock():
    report=dict(tests=checks(),study='New examples, evidence router and file checks frozen before creating the matched questions. Current trial coaching versus the candidate. Same access to the live-first public reader, local snapshots and existing tools. Additional version guard evaluated on file work only. No private data for online trials. No approach can earn credit by blocking all actions.',
      hashes={n:sha(H/n)for n in ['base8.py','bank8.py','sources8.py','revision8.py','lesson8.py','service8.py','tests8.py']},
      library=sha(H/'starting.sqlite3'),earlier=sha(ROOT/'work/qop7/coach.py'))
    f=OUT/'design.json'
    if f.exists():
        p=read(f);p.pop('created');assert p==report
    else:save(f,dict(report,created=now()))
    return report
if __name__=='__main__':print(lock()['tests'])
