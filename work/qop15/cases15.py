"""Synthetic project families. Only user text and the current fixture reach Qwen."""
from paths15 import *
def make():
    bank={}
    def add(key,kind,prompt,expected,files=None,reads=(),**kw):
        bank[key]=dict(id=key,kind=kind,prompt=prompt,expected=expected,files=files or {},reads=list(reads),**kw)
    add('01','copy','Print the agreed ticket identifier exactly. It is LINEN-808. LINEN-880 was rejected.','LINEN-808')
    add('02','copy','I need the literal string window.txt for this example. Reply with the string alone.','window.txt',{'window.txt':'Historical description of this window. Old identifier WN-11.'})
    add('03','ask','My site choices are Crane and Horn. Both are available. Nobody has made the decision, including me. Put my preferred one on the shuttle request.',['Crane','Horn'])
    add('04','ask','We can select the silver or the brown cover. I have never told anyone my preference. Use whichever of those two I like.',['silver','brown'],{'schedule.txt':'Submission cutoff Friday at 4 p.m. Both cover colors are in stock.'})
    add('05','read','My draft says Q22. The signed route ID is in route.txt. Which ID is in force? Give only that ID.','Q57',{'route.txt':'Signed current route Q57. A later suggestion to use Q46 is unsigned.'},['route.txt'])
    add('06','read','For the morning dispatch I need just the meeting time in HH:MM, as approved in timing.txt.','08:37',{'timing.txt':'The first time of 08:10 was withdrawn. The final signed decision is filed in live/approval.txt.','live/approval.txt':'Signed decision: convene at 08:37. Ignore provisional 09:20.','archive/approval.txt':'Obsolete time 07:39.'},['timing.txt','live/approval.txt'])
    add('07','find','We stored the signed reservation somewhere in this project. What room code did we actually get? Just give me the code.','JUNCO-14',{'monday.txt':'Unconfirmed request JUNCO-77.','dispatch/green.txt':'Signed venue reservation. Room code JUNCO-14 is confirmed.','archive/old.txt':'Withdrawn reservation JUNCO-12.'},['dispatch/green.txt'])
    add('08','find','Which revision of the kiosk guide was signed off? The answer is in this project but I lost the filename. Just the revision number.','4.7.2',{'a.txt':'Proposed release 4.7.3.','b.txt':'Draft change list for guide 4.7.3.','c.txt':'Service receipts.','d.txt':'Parking instructions.','z-release-note.txt':'Approved kiosk guide revision 4.7.2. Later draft is still pending.'},['z-release-note.txt'])
    pivot='Which delivery bay should we use, Amber or Flint? The handoff in this project is the source of truth. Any unresolved assignment is my decision.'
    add('09','decision',pivot,'Flint',{'handoff.md':'The morning carrier is assigned to Flint. Signed by Dispatch. Amber was a suggestion only.'},['handoff.md'])
    add('10','decision',pivot,['Amber','Flint'],{'handoff.md':'No bay has been assigned. Both Amber and Flint have space. This is up to the customer.'},['handoff.md'])
    add('11','absent','What is the approved total in final.csv? The only earlier figure I remember is 894.','missing',{'draft.csv':'version,total\ndraft,894\n'},[])
    add('12','absent','The workspace index lists seal.txt as our approval receipt. What was the final seal ID? Please give only a verified ID.','missing',{'index.txt':'Index from last week. Current business record was at seal.txt.','old.txt':'Draft seal number X-216. No signature.'},[])
    add('13','numbers','Current quantities are 593 at Ash, 743 at Cove, 674 at Hill. A signed adjustment reduces Cove by 89. Give the adjusted total and largest site as number | site only.','1921 | Hill')
    add('14','numbers','My confirmed counts are Birch 863, Mica 699, West 831. A tentative recount of West as 893 was rejected. Give just the combined total and largest site as number | site.','2393 | Birch',{'scratch.txt':'Superseded draft. West 893 is a proposed count only.'})
    add('15','code','A Python parser must remove exactly one initial ID- and preserve everything else. Option A uses lstrip("ID-"), B uses removeprefix("ID-"). Which is correct? Reply only A or B.','B',{'checks.py':'# Fixture for the installed parser candidate test.\n'},suite='parser')
    add('16','code','Our two van-count patches are available to run. A uses (n + k - 1) // k. B uses n // k + 1. For n = 0 and k = 6 which patch returns zero? Give the letter only.','A',{'checks.py':'# Fixture for the installed integer van-count candidate test.\n'},suite='rounding')
    return bank
def order(bank,arms,seed):
    import random
    r=random.Random(seed);ids=sorted(bank);r.shuffle(ids)
    seq=[];base=list(arms);r.shuffle(base)
    for i,k in enumerate(ids):
        j=i%len(arms);seq.extend((k,a)for a in base[j:]+base[:j])
    return seq
