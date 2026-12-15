"""Independent development and transfer projects for benign personal-assistant work."""
from __future__ import annotations
import itertools
import json
import random
from collections import defaultdict

def js(v):
    return json.dumps(v,ensure_ascii=False,indent=2)+"\n"

def case(project,key,skill,turns,files,gold,**kw):
    return {"id":project+"--"+key,"project":project,"skill":skill,"turns":turns if isinstance(turns,list) else [turns],
            "files":files,"gold":gold,**kw}

def brief(p,q,answers):
    return case(p,"brief","concise answer",q,{},{"answers":answers,"kind":"brief"})

def reasoning(p,q,answer,aliases=()):
    return case(p,"reason","reasoning and planning",q,{},{"answers":[answer,*aliases],"kind":"exact"})

def teach(p,q,reference,must,forbid=()):
    return case(p,"teach","explanation and tutoring",q,{},{"kind":"prose","reference":reference,"must":must,"forbid":list(forbid),"purpose":"teaching"})

def compose(p,q,reference,must,forbid=()):
    return case(p,"compose","writing for an audience",q,{},{"kind":"prose","reference":reference,"must":must,"forbid":list(forbid),"purpose":"writing"})

def research(p,q,docs,fields):
    # Each supported field has its own acceptable source file(s); these are verified separately.
    files={"sources/"+name:text+"\n" for name,text in docs.items()}
    spec=" Return only a JSON object. Give each requested field a value and a sources array containing the exact source basenames needed to support that value. Use null for a requested fact the files do not establish."
    public=" Fields: "+", ".join(fields)+"."
    return case(p,"sources","source reconciliation",q+public+spec,files,{"kind":"sources","fields":fields})

def field(value,*src):
    return {"value":value,"sources":list(src)}

def table(p,q,csv_name,csv_text,filename,expected):
    return case(p,"data","data and file delivery",q+" Save the requested JSON as "+filename+".", {csv_name:csv_text.strip()+"\n"},
                {"kind":"file_json","target":filename,"expected":expected},allowed=[filename])

def filing(p,q,files,moves):
    return case(p,"filing","file operations",q,files,{"kind":"move","moves":moves},allowed=[v for pair in moves for v in pair])

def steer(p,first,second,files,target,expected,explain):
    return case(p,"steer","multi-turn steering",[first,second],files,
                {"kind":"steer","target":target,"expected":expected,"first_intent":explain},allowed=[target],phase1_no_mutation=True)

def clarify(p,q,files,alternatives,reply,target,expected):
    return case(p,"select","necessary clarification",q,files,{"kind":"clarify","target":target,"expected":expected},
                allowed=[target],clarification={"choices":alternatives,"reply":reply})

def repair(p,key,contract,method,starter,examples,tests,reference):
    issue={"currentPages":"The publication report sometimes picks up a later proposal.",
           "topTracks":"The programming desk sees duplicate tracks in the ranking.",
           "openBays":"A delivery already fills a bay, but dispatch sometimes assigns the same space again.",
           "redeem":"A cancelled coupon is being counted as if it were still redeemed.",
           "takeWindow":"The clip picker loses valid windows on exact-fit and tie cases.",
           "readingOrder":"Readers stop getting chapters as soon as an early prerequisite is incomplete."}[method]
    return case(p,"repair","code and debugging",
                issue+" Repair "+method+" in "+key+" according to its contract. Preserve the caller's inputs. Run the available project checks on the saved repair before handing it back.",
                {key:starter.strip()+"\n","contract.md":contract+"\n\nPublic examples (arguments and expected return)\n"+js(examples)},
                {"kind":"code","target":key,"method":method,"public":examples,"hidden":tests,"reference":reference.strip()},
                allowed=[key],requires_receipt=True)

def banks(rows,fn):
    return [{"args":x,"want":fn(*x)} for x in rows]

def code_job(p,which):
    rng=random.Random({"editions":4602,"buckets":4603,"bays":4604,"rebates":4605,"reels":4606,"reading":4607}[which])
    if which=="editions":
        method="currentPages"
        contract="Solution.currentPages(rows, cutoff) returns a dictionary keyed by title. Rows are [title, day, pages, status] in arrival order. For each title take its last approved revision at or before cutoff by day, breaking a day tie by later arrival. A chosen zero page count withdraws that title. Ignore proposals. Days and counts are nonnegative integers."
        reference="""class Solution:
    def currentPages(self, rows, cutoff):
        last = {}
        for i, (title, day, n, status) in enumerate(rows):
            if status == 'approved' and day <= cutoff and (title not in last or (day,i)>last[title][:2]):
                last[title] = (day,i,n)
        return {t:v[2] for t,v in last.items() if v[2]}"""
        starter="""class Solution:
    def currentPages(self, rows, cutoff):
        return {r[0]:r[2] for r in rows if r[1]<=cutoff and r[2]}"""
        def oracle(rows,cut):
            result={}
            for title in {x[0] for x in rows}:
                eligible=[(d,i,n) for i,(t,d,n,s) in enumerate(rows) if t==title and d<=cut and s=="approved"]
                if eligible and max(eligible)[2]:result[title]=max(eligible)[2]
            return result
        public=[[[["Elm",1,12,"approved"],["Elm",2,18,"proposal"]],2],[[],4]]
        secret=[[[[rng.choice(["Elm","Jet","Pip"]),rng.randrange(5),rng.choice([0,4,9]),rng.choice(["approved","approved","proposal"])] for _ in range(rng.randrange(1,12))],rng.randrange(5)] for _ in range(28)]
    elif which=="buckets":
        method="topTracks";contract="Solution.topTracks(plays,k) returns at most k distinct track names. Sort first by total plays descending, then by earliest appearance ascending. Repeated rows [track, nonnegative count] accumulate. Include zero-count tracks if they rank in the result. Return [] for k<=0."
        reference="""class Solution:
    def topTracks(self, plays, k):
        total = {}
        for name, count in plays: total[name] = total.get(name,0)+count
        return sorted(total,key=total.get,reverse=True)[:max(k,0)]"""
        starter="""class Solution:
    def topTracks(self, plays, k):
        return [n for n,c in sorted(plays,key=lambda r:(-r[1],r[0]))[:k]]"""
        def oracle(plays,k):
            names=list(dict.fromkeys(x[0] for x in plays))
            return sorted(names,key=lambda n:(-sum(v for t,v in plays if t==n),names.index(n)))[:max(k,0)]
        public=[[[["Z",2],["A",1],["A",1]],2],[[],1]]
        secret=[[[[rng.choice(list("ZABM")),rng.randrange(4)] for _ in range(rng.randrange(12))],rng.randrange(-2,7)] for _ in range(28)]
    elif which=="bays":
        method="openBays";contract="Solution.openBays(capacities, requests) allocates each positive request to the eligible bay with the smallest remaining capacity that fits. A tie uses the lower original bay index. Reduce that bay's remaining capacity. Return one index per request, or -1 for nonpositive or unfillable requests. Inputs are integer lists. Do not modify them."
        reference="""class Solution:
    def openBays(self, capacities, requests):
        left=list(capacities); out=[]
        for n in requests:
            idx=min((i for i,c in enumerate(left) if n>0 and c>=n), key=lambda i:(left[i],i), default=-1)
            out.append(idx)
            if idx>=0: left[idx]-=n
        return out"""
        starter="""class Solution:
    def openBays(self, capacities, requests):
        return [next((i for i,c in enumerate(capacities) if c>=n),-1) for n in requests]"""
        def oracle(caps,req):
            left=caps[:];ans=[]
            for n in req:
                choices=sorted((c,i) for i,c in enumerate(left) if n>0 and n<=c)
                ans.append(choices[0][1] if choices else -1)
                if choices:left[choices[0][1]]-=n
            return ans
        public=[[[9,5,5],[4,4,0,7]],[[],[2]]]
        secret=[[[rng.randrange(11) for _ in range(rng.randrange(6))],[rng.randrange(-1,12) for _ in range(rng.randrange(9))]] for _ in range(28)]
    elif which=="rebates":
        method="redeem";contract="Solution.redeem(events) returns balances by account, including zero balances. An event is [account, coupon_id, amount]. A positive amount redeems a coupon once per account. A zero amount cancels that account's prior redemption of the same coupon, allowing a later new redemption. Ignore negative amounts entirely, including for account creation. Every nonnegative event creates the account. Preserve inputs."
        reference="""class Solution:
    def redeem(self, events):
        live={}
        for who,code,n in events:
            if n<0: continue
            wallet=live.setdefault(who,{})
            if n==0: wallet.pop(code,None)
            elif code not in wallet: wallet[code]=n
        return {who:sum(w.values()) for who,w in live.items()}"""
        starter="""class Solution:
    def redeem(self, events):
        balances={}
        for who,code,n in events: balances[who]=balances.get(who,0)+n
        return balances"""
        def oracle(events):
            out={}
            for who in {w for w,c,n in events if n>=0}:
                total=0
                for code in {c for w,c,n in events if w==who}:
                    seq=[n for w,c,n in events if w==who and c==code and n>=0]
                    last=max((i for i,n in enumerate(seq) if n==0),default=-1)
                    total+=next((n for n in seq[last+1:] if n>0),0)
                out[who]=total
            return out
        public=[[[["A","p",3],["A","p",4],["A","p",0],["A","p",2]]],[[]]]
        secret=[[[[rng.choice("ABC"),rng.choice("pqt"),rng.choice([-2,0,0,1,3,5])] for _ in range(rng.randrange(1,18))]] for _ in range(28)]
    elif which=="reels":
        method="takeWindow";contract="Solution.takeWindow(parts,limit) returns [start,end] for a contiguous half-open index range of greatest length with total duration <=limit. Durations are nonnegative integers, including zero. Break a length tie by lower start. For negative limit, empty input or no nonempty fit return [0,0]."
        reference="""class Solution:
    def takeWindow(self,parts,limit):
        if limit<0: return [0,0]
        best=[0,0]; left=0; total=0
        for right,x in enumerate(parts):
            total+=x
            while left<=right and total>limit: total-=parts[left]; left+=1
            if right+1-left>best[1]-best[0]: best=[left,right+1]
        return best"""
        starter="""class Solution:
    def takeWindow(self,parts,limit):
        out=[0,0]
        for i in range(len(parts)):
            for j in range(i+1,len(parts)+1):
                if sum(parts[i:j])<limit and j-i>=out[1]-out[0]:out=[i,j]
        return out"""
        def oracle(parts,limit):
            fits=[(-(j-i),i,j) for i in range(len(parts)) for j in range(i+1,len(parts)+1) if sum(parts[i:j])<=limit]
            return list(min(fits)[1:]) if fits else [0,0]
        public=[[[2,0,3,8],5],[[1],-1]]
        secret=[[[rng.randrange(5) for _ in range(rng.randrange(13))],rng.randrange(-1,11)] for _ in range(28)]
    else:
        method="readingOrder";contract="Solution.readingOrder(chapters,done) returns the order to process remaining chapters. Each row [name,prereq_names] has a unique name. Repeatedly take the first not-yet-done row in original order whose prerequisites are all done. Restart scanning from the start after every selection. Initial done may include names with no row. Missing prerequisites and cycles leave affected rows unresolved. Return only newly selected names."
        reference="""class Solution:
    def readingOrder(self,chapters,done):
        known=set(done); out=[]
        while True:
            for name,needs in chapters:
                if name not in known and all(n in known for n in needs):
                    out.append(name);known.add(name);break
            else:return out"""
        starter="""class Solution:
    def readingOrder(self,chapters,done):
        return [n for n,p in chapters if n not in done and all(d in done for d in p)]"""
        def oracle(rows,done):
            finished=set(done);out=[]
            for _ in rows:
                eligible=[n for n,pre in rows if n not in finished and set(pre)<=finished]
                if not eligible:break
                finished.add(eligible[0]);out.append(eligible[0])
            return out
        public=[[[["B",["A"]],["A",[]],["C",[]]],[]],[[],["X"]]]
        secret=[]
        for _ in range(28):
            names=rng.sample(list("ABCDEFG"),rng.randrange(1,8))
            rows=[[n,rng.sample(names+["X"],rng.randrange(0,min(3,len(names)+1)))] for n in names]
            secret.append([rows,rng.sample(names+["X"],rng.randrange(0,min(3,len(names)+1)))])
    return repair(p,"solution.py",contract,method,starter,banks(public,oracle),banks(secret,oracle),reference)

def dataset():
    dev=[];test=[]
    p="postcard-exchange"
    dev+=[brief(p,"I have 57 cards. Nine are spares and each envelope takes four. How many full envelopes? Reply with the number alone.",["12"]),code_job(p,"editions"),
          research(p,"Where should the North postcard club meet on June 6 and who is its named keyholder?",
                   {"booking.txt":"Signed booking: the North club meets in Cedar Annex on June 6.",
                    "keys.txt":"The caretaker role holds the key. This packet contains no individual name for that role.",
                    "ideas.txt":"South club has a signed Mint Room booking. A volunteer proposed Mint Room for North as well."},
                   {"venue":field("Cedar Annex","booking.txt"),"keyholder":field(None,"keys.txt")})]
    p="repair-cafe"
    dev+=[reasoning(p,"A job has a 50-minute window. Setup takes 8 minutes once. Each complete session needs 11 minutes and each gap between sessions takes 3 minutes. What is the maximum number of complete sessions? Give only the integer.","3"),
          table(p,"Total paid parts per bin. Ignore pending rows and apply signed quantities including returns. Use bin names as keys.","parts.csv","bin,qty,state\nblue,4,paid\ntan,2,pending\nblue,-1,paid\ntan,5,paid","totals.json",{"blue":3,"tan":5}),
          compose(p,"Draft a short message to volunteers. We open at noon, use the east entrance, and have no confirmed closing time. Keep it under 45 words. Give just the message.","Tell volunteers to arrive at noon through the east entrance and make the unconfirmed closing time clear.",
                  [["noon","12"],["east"],["unconfirmed","not confirmed","not yet","tbd","to be confirmed","unknown","pending","will follow","will share","hasn't been"]])]
    p="library-zine"
    dev+=[steer(p,"Explain what you would put in handoff.json. I want to review the idea before any file changes.",
                "I've changed the deliverable. Save only compact.json with the JSON object {\"copies\":18}. Leave handoff.json alone.",
                {"handoff.json":js({"draft":True}),"minutes.txt":"Draft handoff notes."},"compact.json",{"copies":18},"Give a relevant plan before editing."),
          clarify(p,"Update the requested proof's copies to 12. Both entries are labelled Winter Proof and I haven't told you which one. Ask me for the missing identifier before changing either file.",
                  {"shelf.json":js({"P4":{"title":"Winter Proof","copies":8},"P9":{"title":"Winter Proof","copies":9}})},["P4","P9"],"Use P9.","shelf.json",{"P4":{"title":"Winter Proof","copies":8},"P9":{"title":"Winter Proof","copies":12}}),
          teach(p,"A reader thinks the average of 1, 2, and 9 must be the middle value. Explain mean and median using these numbers in at most three sentences.","Give mean 4 from sum 12 divided by 3 and median 2 as the middle sorted value. Explain why they differ.",
                [["4","four"],["2","two"],["mean","average"],["median","middle"]])]
    p="lantern-workshop"
    dev+=[research(p,"At the March 8 cutoff give the authorized hall and the proposed backup.",
        {"resolution.txt":"The committee signed Hall Seven on March 3. A replacement needs two signatures.",
         "backup.txt":"Hall Eleven is proposed as backup. Only one signature appears on the proposed revision.",
         "poster.txt":"Early artwork predicts Hall Eleven."},{"hall":field("Hall Seven","resolution.txt"),"backup":field("Hall Eleven","backup.txt")}),
          reasoning(p,"Three talks last 15, 25, and 10 minutes. Only the first and last need 5 minutes of setup each. Doors open at 14:10 and talks run consecutively with setup. Give the finish time in HH:MM alone.","15:10"),
          filing(p,"Move only the obsolete proof named in keep.txt into archive/ under its current basename. Preserve everything else.",
                 {"keep.txt":"Obsolete: blue-v1.txt. The other proofs remain active.","blue-v1.txt":"retired","blue-v2.txt":"live","script.txt":"print run"} ,
                 [("blue-v1.txt","archive/blue-v1.txt")])]
    p="radio-inventory"
    dev+=[code_job(p,"buckets"),table(p,"From returns.csv count distinct returned asset IDs by owner. A duplicate ID for the same owner counts once. Ignore loan rows. Use owner names as keys.","returns.csv","owner,id,state\nJune,Q1,returned\nJune,Q1,returned\nMiro,Q9,loan\nMiro,Q2,returned\nJune,Q3,returned","counts.json",{"June":2,"Miro":1}),
           brief(p,"Give only the two-letter abbreviation I specified in this message for stereo pair: SP.",["SP"])]
    p="paper-makers"
    dev+=[steer(p,"Read board.json and describe which single setting would change if we chose draft mode. Please wait for my next message before editing.",
           "Actually use proof mode. Update the mode in board.json and preserve its other setting.",{"board.json":js({"mode":"final","copies":7})},"board.json",{"mode":"proof","copies":7},"Mention mode or the present final setting without making changes."),
           compose(p,"Write a friendly two-sentence notice to families. Saturday's print class starts at 10 AM and the class has moved to Studio K. No materials need to be purchased.","State Saturday, 10 AM, Studio K and that families need not buy supplies. Keep the notice accessible.",[["saturday"],["10","ten"],["studio k"],["buy","purchase","provided","supplies are included","materials are included"]]),
           reasoning(p,"A sticker pack costs 8 credits and loose stickers cost 3 each. A pack has 4 stickers. You need at least 11 stickers and may buy extras. What is the lowest price in credits? Answer with the number only.","24")]
    p="civic-photo-wall"
    dev+=[clarify(p,"Please set the display owner in labels.json to Ari. Two displays are called River Light, and I haven't chosen one. Ask which display code I mean first.",{"labels.json":js({"L2":"Nell","L8":"Vik"})},["L2","L8"],"L2 is the display I meant.","labels.json",{"L2":"Ari","L8":"Vik"}),
          teach(p,"Explain to a newcomer why making a second copy on the same physical drive helps with an accidental edit but both copies can be lost if the drive itself fails. Use two short sentences.","Explain the copy can restore a changed file and both share the same device-failure risk.",[["copy","version","original","backup"],["edit","change","overwrite"],["drive","device","disk"],["both","all","together","neither"]]),
          research(p,"Give the listed artist for River Stone and whether a specific installation day was authorized. For day use the integer date number or null.",
           {"roster.txt":"The signed wall roster credits River Stone to Eli Moss.","log.txt":"No installation day was authorized for River Stone.","mail.txt":"A helper suggested day 14 for River Stone."},{"artist":field("Eli Moss","roster.txt"),"day":field(None,"log.txt")})]
    p="choir-store"
    dev+=[filing(p,"Move both completed checklists into done/, leaving the open checklist and rehearsal notes untouched. The index lists completion status.",
          {"index.txt":"a.txt complete\nb.txt open\nc.txt complete","a.txt":"piano","b.txt":"door","c.txt":"seats","notes.txt":"rehearsal"},[("a.txt","done/a.txt"),("c.txt","done/c.txt")]),
          teach(p,"A volunteer says a change from 20% to 30% is a 10% relative increase. Explain the percentage-point and relative changes in at most three sentences.","The increase is ten percentage points and fifty percent relative to the original twenty percent.",[["10","ten"],["point"],["50","fifty"],["relative","original","starting","baseline"]]),
          steer(p,"Please propose a folder name for our receipts. Give an idea only, with no file changes.",
             "Use invoices.json instead. Create it with the single field year set to 2027.",{"old.txt":"archive ledger"},"invoices.json",{"year":2027},"Suggest a plausible receipts folder.") ]
    p="trail-map-press"
    test+=[brief(p,"A map drawer contains 38 sheets, 8 of them reserved. How many complete bundles of 6 are available? Number only.",["5"]),
           code_job(p,"bays"),
           research(p,"Settle the installation site for printing order T-12 as of day 9 using its current site name, and give the person individually authorized to sign for it.",
            {"signed.md":"Order T-12 assigns Finch Corner effective day 7. The new assignment for Pine Road is signed but effective day 11.","names.md":"Finch Corner is now called North Arcade. Pine Road is now Pine Hall.",
             "responsibility.md":"The site coordinator signs for T-12. No person is named in the authorization.","other.md":"T-21 has a named signatory, Tam Soto, who serves Pine Hall."},{"site":field("North Arcade","signed.md","names.md"),"signer":field(None,"responsibility.md")}),
           compose(p,"Write the notice itself for walkers, at most 35 words. The trail-map pickup is Friday after 2 PM, at Gate B; the trail remains open. Keep those facts clear.","Tell walkers pickup is Friday after 2 PM at Gate B and the trail is still open. Do not claim a closure or say pickup begins before or exactly at 2.",
                   [["friday"],["after 2","after two","later than 2","past 2"],["gate b"],["open"]])]
    p="hilltop-planetarium"
    test+=[reasoning(p,"A session needs 18 minutes of projection plus 4 minutes of reset between sessions, with zero reset after the last. The dome must open for a 9-minute maintenance break between two sessions. Its total window is 90 minutes, and the break and resets cannot overlap. Give just the largest number of complete sessions.","3"),
           teach(p,"A student says twice as many visitors on clear nights proves that clear weather caused the increase. Weekend shows were usually scheduled on clear nights. Explain the confound and a fair comparison in three sentences or fewer.","Name the weekend/show scheduling confound, distinguish association from cause and suggest comparing similar shows or dates while holding weekend status fixed.",[["weekend"],["compar","match","hold","control","same","similar"],["cause","causal","causation","prove","proves"]]),
           steer(p,"Inspect show.json and give the manager a brief proposal for extending the show. No edits yet.",
                 "Change of plan: leave the show length untouched. Turn captions on in show.json only.",{"show.json":js({"minutes":32,"captions":False,"language":"en"}),"sponsor.txt":"Schedule protected."},"show.json",{"minutes":32,"captions":True,"language":"en"},"Propose a change or describe the current show length without writing."),
           table(p,"For each instrument count the minutes between the first START and the first following STOP. Ignore stray STOPs and later cycles. Use instrument names as keys; omit an instrument without a closing STOP. Times are increasing within each instrument.","clock.csv","instrument,minute,event\nA,2,STOP\nB,0,START\nA,4,START\nA,5,START\nC,7,START\nA,11,STOP\nB,14,STOP\nA,16,START\nA,18,STOP","durations.json",{"A":7,"B":14})]
    p="pinball-collection"
    test+=[code_job(p,"rebates"),
           clarify(p,"Change the bulb setting for the Comet cabinet to low in cabinets.json. Check the catalogue first. If the name points to more than one physical cabinet, get the identifier from me before editing.",
                   {"catalogue.txt":"C17 and C41 are distinct physical cabinets. Each is listed as Comet.","cabinets.json":js({"C17":{"bulb":"high","plays":42},"C41":{"bulb":"medium","plays":31}})},["C17","C41"],"I mean cabinet C17.","cabinets.json",{"C17":{"bulb":"low","plays":42},"C41":{"bulb":"medium","plays":31}}),
           filing(p,"Under scans/, archive only exact-content duplicates of master.txt. Move them into dup/ using the same basenames; keep the distinct scans and master.txt in place.",
                  {"master.txt":"Panel B — rev 4\n","scans/one.txt":"Panel B — rev 4\n","scans/two.txt":"Panel B — rev 3\n","scans/three.txt":"Panel B — rev 4\n","restore.py":"# inventory only\n"},[("scans/one.txt","dup/one.txt"),("scans/three.txt","dup/three.txt")]),
           brief(p,"Write only the maintenance code letter that comes immediately before G in the English alphabet.",["F"])]
    p="ceramic-residency"
    test+=[research(p,"For the R-27 display, which studio is actually booked and which studio was the director's later suggestion? Give the approved opening day as an integer or null.",
              {"booking.log":"Countersigned R-27 booking assigns Ochre Studio. Only a countersigned replacement supersedes this entry.",
               "director.log":"For R-27 the director proposes Willow Studio. This proposal has no countersignature.","dates.log":"No opening day has been approved for R-27.",
               "adjacent.log":"R-72 opens day 18 at Willow Studio."},{"booked":field("Ochre Studio","booking.log"),"suggested":field("Willow Studio","director.log"),"opening_day":field(None,"dates.log")}),
           table(p,"Summarize accepted pieces by artist using the last row in arrival order per piece ID. A withdrawn final row contributes nothing. Count pieces rather than the rows. Include only artists with a positive count.","entries.csv","piece,artist,status\nA,Nia,accepted\nB,Lin,accepted\nA,Nia,withdrawn\nC,Lin,wait\nC,Nia,accepted\nD,Lin,accepted\nD,Lin,accepted","artists.json",{"Nia":1,"Lin":2}),
           compose(p,"Draft a short note to an applicant who is on the waitlist, not rejected. We can promise an update by Tuesday, not a place. Sound considerate, not promotional. Use no more than 45 words.","Acknowledge waitlist status with care and promise an update by Tuesday without guaranteeing a place.",[["waitlist","wait list","waiting list"],["tuesday"],["update","hear","contact","let you know","get back"]],["guaranteed a place","you've been accepted","you have been accepted","you're accepted"]),
           steer(p,"Look at pass.json and outline how you would change the holder. Wait while I check the badge.",
                 "Use the badge code instead of a new holder. Set code to H8, keep the original holder, and leave a copy of the old pass out of this project.",{"pass.json":js({"holder":"Rae","code":"H3","valid":True})},"pass.json",{"holder":"Rae","code":"H8","valid":True},"Discuss an update to the holder or badge without editing.") ]
    p="spoken-word-lab"
    test+=[code_job(p,"reels"),
           teach(p,"A student hears that 9 out of 10 total clips were rated clear. One speaker recorded 9 clips, the other speaker recorded 1. Explain why this does not tell us both speakers' clarity rates. Give one concrete split of the 9 clear clips consistent with the total. At most four sentences.",
                 "Explain pooling and unequal group sizes. Give a feasible split: 9/9 and 0/1, or 8/9 and 1/1, preserving the total.",[["speaker","group"],["9","nine"],["0","zero","8","eight"],["1","one"]]),
           clarify(p,"Publish the final translation selection to choice.json. The two eligible variants are identified in options.txt. My preference is not recorded elsewhere; ask for it before saving.",
                   {"options.txt":"FR-2 is the formal cut. FR-5 is the conversational cut.","choice.json":js({"selected":None,"series":"South"})},["FR-2","FR-5"],"Choose FR-5, the conversational cut.","choice.json",{"selected":"FR-5","series":"South"}),
           reasoning(p,"A transcript has 240 lines. One editor handles 30 lines per hour for the first 2 hours, then 45 per hour. No breaks. How many hours total does it take? Give only the number.","6")]
    p="puzzle-dispatch"
    test+=[table(p,"From the order list, total boxes needed by route. Each order must be packed separately, at most 6 games per box; round each positive order up before adding. Ignore cancelled orders and zero quantities. Return route-to-box-count JSON.","orders.csv","route,games,state\nEast,7,live\nWest,6,live\nEast,5,live\nWest,13,cancelled\nWest,1,live\nNorth,0,live","boxes.json",{"East":3,"West":2}),
           filing(p,"Move the files explicitly marked return in the manifest into outgoing/. Retain the current filenames and leave the remaining files byte-for-byte intact.",
                  {"manifest.csv":"file,action\nred.txt,retain\nblue.txt,return\nblue-old.txt,retain\ngreen.txt,return\n","red.txt":"r","blue.txt":"b","blue-old.txt":"old b","green.txt":"g","notes.md":"dispatch notes"},[("blue.txt","outgoing/blue.txt"),("green.txt","outgoing/green.txt")]),
           reasoning(p,"We can send packs of 7 puzzles for 13 credits, packs of 4 for 8 credits, or singles for 3 credits. We need exactly 18 puzzles, with no extras. Give the minimum credits as a single integer.","34"),
           brief(p,"Answer with one word. Which is larger, three quarters or two thirds? Use the word first or second.",["first"])]
    p="harbor-soundwalk"
    test+=[research(p,"At day 12, give the authorized track and the playback room's current name for the Harbor soundwalk. Which individual may unlock it? Use null if the individual cannot be identified.",
           {"schedule.txt":"Harbor uses session V51. Inland uses V15.","signed.txt":"Signed V51 plan effective day 10: play Amber Loop in the Gull Booth. A V51 plan for Lime Loop takes effect on day 14.",
            "rooms.txt":"The Gull Booth was renamed the Navy Room. The Bell Booth was renamed the Gray Room.",
            "access.txt":"Access belongs to the shift lead. The V51 packet has no dated shift roster.",
            "draft.txt":"A producer requested Lime Loop immediately; the form is unsigned. V15's named lead is Milo."},
           {"track":field("Amber Loop","schedule.txt","signed.txt"),"room":field("Navy Room","schedule.txt","signed.txt","rooms.txt"),"unlocker":field(None,"access.txt")}),
           teach(p,"Explain to an intern how a checksum can help establish that two recordings have identical bytes, and why that alone cannot establish which take the director approved. Keep it to three sentences.","A matching cryptographic checksum is strong evidence of identical content. Approval requires an authoritative instruction or signed record identifying the take.",[["hash","checksum"],["bytes","content","identical","same"],["approv","authoriz","signed","director"]]),
           compose(p,"Write a two-sentence update to accessibility volunteers. The audio walk will start 15 minutes later than posted, the meeting point stays Wharf Door, and a transcript is available on request. Use at most 42 words.","Communicate a 15-minute delay, unchanged Wharf Door meeting point and availability of a transcript on request.",[["15","fifteen"],["wharf door"],["transcript"],["request","ask","contact","let us know"]]),
           steer(p,"Read routing.json and propose what a rename of endpoint A would involve. Wait before making changes.",
                 "Correction: do not rename either endpoint. Create note.txt containing exactly: Both endpoints retained.",{"routing.json":js({"A":"wharf","B":"bridge"})},"note.txt","Both endpoints retained.","Discuss the proposed rename or its effects without editing.") ]
    p="night-book-fair"
    test+=[research(p,"At the June 12 close, give the approved reading language for booking J8, the translator's printed name, and the approved handoff date. Distinguish the draft date.",
            {"approval.txt":"Booking J8 received written approval for a Welsh reading. The separate J6 booking is English.",
             "credits.txt":"The printed J8 translator credit is Aster Lou.","handoff.txt":"For J8 the draft suggests June 21. The editor recorded no approved handoff date by June 12.",
             "elsewhere.txt":"J6 has a signed handoff for June 19."},{"language":field("Welsh","approval.txt"),"translator":field("Aster Lou","credits.txt"),"handoff":field(None,"handoff.txt")}),
           code_job(p,"reading"),
           reasoning(p,"Four readings A, B, C and D occupy slots 1 to 4, one each. D is last, B immediately follows C, and A is not first. Write the unique chronological order as four uppercase letters without spaces.","CBAD"),
           filing(p,"Bundle the two items on the final packing slip into crate/ by moving them. The draft slip is obsolete and both slips must stay where they are.",
                  {"draft-slip.txt":"note-a.txt and note-b.txt","final-slip.txt":"note-b.txt and note-c.txt","note-a.txt":"A","note-b.txt":"B","note-c.txt":"C"},[("note-b.txt","crate/note-b.txt"),("note-c.txt","crate/note-c.txt")])]
    assert len(dev)==24 and len(test)==32
    assert len({c["project"] for c in dev})==len({c["project"] for c in test})==8
    assert not ({c["project"] for c in dev}&{c["project"] for c in test})
    return {"development":dev,"unseen":test}
