"""A separate follow-up selected *after* discovery results. No persisted web page bodies."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from live31 import Client,save,stamp
def probe():
    with Client()as c:
        v=c.call('search_sources',query='Mariner 10',collection='citations',domain='nasa.gov')
        first=v['results'][0]
        assert first['url'].rstrip('/')=='https://science.nasa.gov/mission/mariner-10'
        doc=c.call('read_source',url=first['ref'],focus='Mercury')['documents'][0]
        assert doc['status']=='opened'and doc['url'].rstrip('/')==first['url'].rstrip('/')
        sel=c.call('inspect_source',source_id=doc['source_id'],action='find',query='Mercury')
        assert sel['matched_start_blocks']>0
        return dict(at=stamp(),scope='Targeted follow-up on one exposed miss. Uses a changed query and explicit domain. Exclude from discovery comparison.',
         entry=first['discovered_on'],target=doc['url'],format=doc['format'],content_sha256=doc['sha256'],found_blocks=sel['matched_start_blocks'])
if __name__=='__main__':
    data=probe();save('citation-example.json',data);print(data)
