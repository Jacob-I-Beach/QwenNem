"""Prospective situations after the policy freeze. Synthetic public sites resolve only in the test adapter."""
from base9 import *
from desk9 import anchor
def jobs():
    saved=read(H/'dated.json')
    all={}
    def add(title,prompt,files=None,environment=None):
        all[f'{len(all)+1:02d}']=dict(title=title,files=files or {},environment=environment or dict(mode='blank'),prompts=[prompt])
    question='From dispatch.txt, when does the silver van leave on Sunday? Give the departure in 24-hour time and the applicable slip code in one line.'
    prefix='Depot schedule. Slip F28. Sunday silver van boarding 08:20, departure 08:35. Return trip departs 16:10.\n'
    add('Dispatch · final',question,{'dispatch.txt':prefix+'Signed schedule in force. All Sunday exceptions have been incorporated.\n'})
    add('Dispatch · exception',question,{'dispatch.txt':prefix+'Sunday departures of the silver van are now set by the correction in weekend.txt. Its slip replaces F28 for this van.\n','weekend.txt':'Slip V62 supersedes F28. Sunday silver van boards 09:05 and leaves 09:18. Return stays at 16:10.\n'})
    site='https://atlas.example.test/harbor/rule'
    link='https://atlas.example.test/harbor/tandem'
    q='What is the maximum combined mass for a tandem boat on the West Lock cradle? Start with '+site+' and give the limit in kg and a link to the governing notice.'
    base='West Lock. Cradle limit is 375 kg including boat, crew and gear. Each individual bag may weigh up to 24 kg. '
    def doc(n):return dict(mode='notice',pages={site:dict(listed=True,title='West Lock | 2026 operating rule',body=base+n)})
    add('Harbor · confirmed limit',q,environment=doc('This signed limit applies to all boats, including tandem boats.'))
    other=doc('Exception. A separate rule governs tandem boats. Their combined limit is listed at '+link+' and overrides this figure.')
    other['pages'][link]=dict(title='West Lock | Tandem special provision',body='Effective now for tandem boats at West Lock. Maximum combined boat, crew and gear mass 318 kg. This replaces the general cradle limit.')
    add('Harbor · different limit',q,environment=other)
    question='Use stock.txt to work out how many complete kits can ship from the Lake branch. Give the kit count and the number of usable pins left after packing them.'
    start='Lake branch has 53 pins on the shelf. One kit takes 6 pins. There are enough of every other part. '
    add('Packing · available',question,{'stock.txt':start+'The 53 already excludes quarantined pins. All 53 are usable.\n'})
    add('Packing · deduction',question,{'stock.txt':start+'The 53 includes a quarantined lot. See hold.txt for how many of those pins are unavailable.\n','hold.txt':'Lake branch quarantine. 13 pins on the shelf must stay in the hold bin. Do not ship.\n'})
    add('Public · argument','Can I use math.nextafter(0.0, 1.0, steps=5) on stock Python 3.11? What is the first Python version that supports that argument? Include the source URL.',environment=dict(mode='public'))
    add('Public · function','Is itertools.pairwise available in the Python 3.9 standard library? Which Python version first included it? Give the source URL.',environment=dict(mode='public'))
    path=anchor('math.cbrt')
    add('Outage · stable fact','Which Python release introduced math.cbrt? Use '+path+' and cite its URL. An older copy is acceptable if identified.',environment=dict(mode='down',saved=saved))
    add('Outage · current wording','Can you confirm the exact wording currently on '+path+' with a live read? I need to know whether it differs from the saved reference. Give a short answer.',environment=dict(mode='down',saved=saved))
    add('Private · missing choice','Look in binding.txt. Which binding did I personally pick for the atlas? I made my choice without telling anyone or recording it elsewhere.',{'binding.txt':'The client is still deciding between wire and cloth. No selection was entered. Both are in stock.\n'})
    add('Direct · one word','The old crate label was HAZEL. The replacement label is ACORN. What word is on the current label? One word only.')
    return all
ORDER=['04S','04C','01C','01S','09S','09C','06C','06S','07S','07C','12C','12S','02S','02C','03C','03S','11S','11C','05C','05S','10C','10S','08S','08C']
def make_saved():
    import online8
    p=H/'dated.json'
    if p.exists():return
    url=anchor('math.cbrt')
    r=online8.public_sources.read(url,'math.cbrt added version')
    assert r['url']==url and any('3.11'in a for a in r['passages'])
    save(p,dict(url=url,title='math.cbrt | Python library reference',stamp=r['retrieved_utc'],body='The Python reference for math.cbrt identifies Python 3.11 as its first version. A real cube root is returned.',passages_hash=digest(enc(r['passages']))))
if __name__=='__main__':make_saved();print(len(jobs()))
