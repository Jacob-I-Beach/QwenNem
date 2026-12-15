"""Audit only synthetic regenerated requests and report occurrence counts. No raw profile strings retained."""
from common import *
from projects import JOBS
import re,threading
def find(text):
    return {'original_folder':text.casefold().count(ROOT.name.casefold()),
      'phrase_or_slug':len(re.findall(r'(?i)at[-_ ]*least[-_ ]*50',text)),
      'literal_phrase':text.casefold().count('at least 50'),
      'standalone_50':len(re.findall(r'(?<!\d)50(?!\d)',text))}
def capture():
    import desktop as d
    n=d.n
    holder=[]
    def inspect(g,q,phase):
        if not holder:
            areas=[dict(component='message '+str(i)+' '+m.get('role',''),**find(n.compact(m)))for i,m in enumerate(q['messages'])]
            areas.append(dict(component='tools',**find(n.compact(q.get('tools',[])))))
            blob=n.compact(q)
            norm=re.sub(r'run-.{8}\\\\chats\\\\conversation-[a-f0-9]{64}','<active>',blob)
            holder.append(dict(counts=areas,total=find(blob),normalized=digest(norm.encode()),user=find(g.case['prompt'])))
        return b''.join(n.cassette('Isolated request captured.')),'Isolated request captured.',False,'stop'
    n.generate=inspect
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=False;thread=threading.Thread(target=g.serve_forever,daemon=True);thread.start()
        try:n.run_one(g,'08A')
        finally:g.shutdown();thread.join(3)
    data=holder[0]
    data['checked']={suffix:read(HERE/'receipts'/('08'+suffix+'.json'))['calls'][0]['normalized']==data['normalized']for suffix in 'ASM'}
    data['limits']='Fresh reconstruction of the envelope request with a scripted reply. Only counts and normalized hashes are retained. The original session identifiers differ. Presence alone does not establish influence.'
    print(data)
    save(OUT/'workspace-audit.json',data)
if __name__=='__main__':capture()
