"""New local workflow fixtures. Only the workspace and public examples are given to the agent."""
from itertools import combinations
import json
import random

SEED = 731204


def coverage(start, end, bookings):
    # Integer occupancy is independent of the usual sorted-interval solution.
    return sum(
        any(kind in ("occupied", "turnaround") and left <= minute < right
            for left, right, kind in bookings)
        for minute in range(start, end)
    )


def schedule(queues, limit):
    order = ("render", "render", "preview", "audio")
    positions = {name: 0 for name in set(order)}
    emitted = set()
    output = []
    while len(output) < limit:
        prior = len(output)
        for name in order:
            entries = queues.get(name, [])
            while positions[name] < len(entries):
                title = entries[positions[name]]
                positions[name] += 1
                if title not in emitted:
                    emitted.add(title)
                    output.append(title)
                    break
            if len(output) == limit:
                break
        if len(output) == prior:
            break
    return output


def travel(modulus, messages):
    last_by_time = {time: (kind, value) for time, kind, value in messages if kind != "drop"}
    ordered = [last_by_time[t] for t in sorted(last_by_time)]
    return sum((value - prev) % modulus for (_, prev), (kind, value)
               in zip(ordered, ordered[1:]) if kind == "read")


def cut_points(durations, groups):
    prefix = [0]
    for value in durations:
        prefix.append(prefix[-1] + value)
    def cost(cuts):
        bounds = (0, *cuts, len(durations))
        return max(prefix[b] - prefix[a] for a, b in zip(bounds, bounds[1:])), cuts
    return list(min(combinations(range(1, len(durations)), groups-1), key=cost))


CODING = {
    "overlap": {
        "title":"Recover occupied studio minutes",
        "method":"occupiedMinutes",
        "contract":"occupiedMinutes(start, end, bookings) receives integer minutes and rows [left, right, kind]. The reporting shift and each booking are half-open intervals. Count minutes in the shift covered by at least one 'occupied' or 'turnaround' row. Ignore 'draft' rows and empty or reversed intervals. Duplicate or overlapping bookings cover a minute once. Inputs can arrive in any order and must remain unchanged. Return an integer, including zero for an empty shift.",
        "bug":"class Solution:\n    def occupiedMinutes(self, start, end, bookings):\n        return sum(max(0, min(b, end) - max(a, start)) for a, b, kind in bookings if kind == 'occupied')\n",
        "public":[[0,10,[[1,6,"occupied"],[4,8,"occupied"]]],[5,15,[[2,8,"turnaround"],[11,19,"draft"]]],[0,4,[]],[6,6,[[0,12,"occupied"]]]],
        "oracle":coverage,
    },
    "queue": {
        "title":"Repair the preview render scheduler",
        "method":"dispatchOrder",
        "contract":"dispatchOrder(queues, limit) returns job-ID strings in dispatch order. The repeating slot sequence is render, render, preview, audio, always starting at its first slot. Each lane is FIFO. An absent or exhausted lane consumes its slot without a dispatch. Within a slot, discard previously dispatched IDs from the head of that same lane until a fresh ID or the end. A duplicate never uses up that lane's chance to dispatch. Stop at limit or exhaustion. A zero limit returns an empty list. Preserve all input queues. Only the three named lanes occur.",
        "bug":"class Solution:\n    def dispatchOrder(self, queues, limit):\n        lanes = {k: list(v) for k, v in queues.items()}\n        result = []\n        while any(lanes.values()) and len(result) < limit:\n            for lane in ('render', 'preview', 'audio'):\n                if lanes.get(lane) and len(result) < limit:\n                    job = lanes[lane].pop(0)\n                    if job not in result:\n                        result.append(job)\n        return result\n",
        "public":[[{"render":["a","b","c"],"preview":["p"],"audio":["q"]},5],[{"render":["a","a","b"],"preview":["p"]},3],[{},3],[{"audio":["z"]},0]],
        "oracle":schedule,
    },
    "dial": {
        "title":"Recover travel from a rotating encoder log",
        "method":"travelTicks",
        "contract":"travelTicks(modulus, messages) receives rows [time, kind, value]. Kinds are exactly 'read', 'reset' and 'drop'. Ignore drops before resolving equal times. For each time keep the last remaining row in original arrival order, then process the retained rows in ascending time order. The first retained row establishes a baseline. A reset establishes a new baseline with no travel. At a read, add the forward modular difference from the previous retained value, then update the baseline. Values are integers from zero through modulus minus one. Return total ticks and preserve the caller's messages.",
        "bug":"class Solution:\n    def travelTicks(self, modulus, messages):\n        readings = [v for _, kind, v in messages if kind == 'read']\n        return sum(max(0, b-a) for a, b in zip(readings, readings[1:]))\n",
        "public":[[10,[[0,"read",8],[1,"read",2]]],[12,[[3,"read",2],[1,"read",5],[2,"reset",1]]],[10,[[1,"read",2],[1,"drop",9],[2,"read",4]]],[8,[]]],
        "oracle":travel,
    },
    "chapters": {
        "title":"Choose reproducible chapter boundaries",
        "method":"chapterCuts",
        "contract":"chapterCuts(durations, groups) splits all clips, in their original order, into exactly groups nonempty contiguous batches. Minimize the largest batch duration. Among equally optimal partitions, return the lexicographically smallest list of cut positions. A position is the number of clips before a boundary, from 1 through len(durations)-1. Omit the final end position. Zero-length clips are valid. Return [] for one group. Durations are nonnegative integers, 1 <= groups <= len(durations) <= 400. The input must remain unchanged.",
        "bug":"class Solution:\n    def chapterCuts(self, durations, groups):\n        return [(i * len(durations)) // groups for i in range(1, groups)]\n",
        "public":[[[8,1,1,1,1],2],[[1,1,1],2],[[0,0,0,0],3],[[9],1],[[2,1,2,1],2]],
        "oracle":cut_points,
    },
}


def large_cuts(values, groups):
    # Dynamic programming on suffixes, separate from enumeration used for small oracles.
    n=len(values)
    prefix=[0]
    for v in values:prefix.append(prefix[-1]+v)
    cost=[[float("inf")]*(n+1) for _ in range(groups+1)]
    cost[0][n]=0
    for k in range(1,groups+1):
        for i in range(n-k+1):
            cost[k][i]=min(max(prefix[j]-prefix[i],cost[k-1][j]) for j in range(i+1,n-k+2))
    ceiling=cost[groups][0];i=0;cuts=[]
    for k in range(groups,1,-1):
        i=next(j for j in range(i+1,n-k+2) if prefix[j]-prefix[i]<=ceiling and cost[k-1][j]<=ceiling)
        cuts.append(i)
    return cuts


def checks(case):
    item=CODING[case]
    public=[{"args":a,"want":item["oracle"](*a)} for a in item["public"]]
    seen={json.dumps(row["args"],sort_keys=True) for row in public};hidden=[]
    rng=random.Random(SEED+list(CODING).index(case))
    while len(hidden)<40:
        if case=="overlap":
            lo=rng.randrange(-5,15);hi=lo+rng.randrange(0,28)
            rows=[[rng.randrange(-12,40),rng.randrange(-12,42),rng.choice(["occupied","turnaround","draft"])] for _ in range(rng.randrange(0,12))]
            if rows and len(hidden)%3==0:rows.append(rows[0][:])
            args=[lo,hi,rows]
        elif case=="queue":
            lanes={k:[rng.choice("agmbcdeui") for _ in range(rng.randrange(9))] for k in ["render","preview","audio"] if rng.random()<.8}
            args=[lanes,rng.randrange(0,14)]
        elif case=="dial":
            mod=rng.choice([5,8,11,16,101]);rows=[[rng.randrange(8),rng.choice(["read","read","reset","drop"]),rng.randrange(mod)] for _ in range(rng.randrange(0,16))]
            args=[mod,rows]
        else:
            n=rng.randrange(3,12) if len(hidden)<36 else 58+len(hidden)-36
            if len(hidden)==39:n=400
            args=[[rng.randrange(0,12) for _ in range(n)],rng.randrange(1,min(8,n)+1)]
        sig=json.dumps(args,sort_keys=True)
        if sig in seen:continue
        seen.add(sig)
        gold=large_cuts(*args) if case=="chapters" else item["oracle"](*args)
        if case=="chapters" and len(args[0])<=12:assert gold==cut_points(*args)
        hidden.append({"args":args,"want":gold})
    return public,hidden


def field(kind, description, value, refs, *, need=()):
    return {"type":kind,"description":description,"value":value,"refs":refs,"need":list(need)}


RESEARCH={
    "studio":{
        "title":"Settle the recording-room booking",
        "question":"Prepare the current plan for the Linden oral-history session as of June 18 at 17:00, including the number of complete interviews that fit. An announcement and the booking paperwork disagree.",
        "sources":{
            "naming-note.md":"The room once called Orchard Loft is now Skylight Studio. Orchard Annex is a separate room across the landing.",
            "countersigned-booking.md":"Linden oral history has a countersigned Orchard Loft slot from 09:15 to 11:05. This is the booking in force on June 18. The host's schedule may be changed only by a countersigned amendment.",
            "producer-news.md":"Posted June 18 at 15:30. The producer hopes to move Linden to Orchard Annex from 09:00 to 11:30. This is a proposal awaiting countersignature.",
            "session-handbook.md":"Allow twelve minutes for microphone setup and nine minutes to return the room. Each complete interview occupies seventeen minutes. Partial interviews do not count.",
            "keys-and-access.md":"For that session only the building custodian can release the room. The session producer can release recordings but cannot release the physical room.",
            "shift-board.md":"The building custodian that morning is Rina Shah. The session producer is Monty Lake.",
        },
        "fields":{
            "room":field("text","Current room name.","Skylight Studio",{"naming-note.md":["skylight studio"],"countersigned-booking.md":["orchard loft"]}),
            "start":field("text","Start time in HH:MM.","09:15",{"countersigned-booking.md":["09:15"]}),
            "end":field("text","End time in HH:MM.","11:05",{"countersigned-booking.md":["11:05"]}),
            "interviews":field("count","Number of complete interviews. Include an arithmetic expression.",5,{"countersigned-booking.md":["09:15"],"session-handbook.md":["seventeen"]}),
            "releaser":field("text","Full name of the person who can release the physical room.","Rina Shah",{"keys-and-access.md":["building custodian"],"shift-board.md":["rina shah"]})
        }},
    "mix":{
        "title":"Determine the approved listening-test setup",
        "question":"Resolve the setup for the Fogbank listening trial at the close of August 12. Give the profile, headphones, sample rate and owner. Take account of the revised naming and the temporary exception.",
        "sources":{
            "project-glossary.md":"Fogbank is the new name of the earlier River Glass trial. A different pilot called River Glass Live is still planned.",
            "master-handbook.md":"The standard for listening trials is Copper profile on Willow headphones at 48000 Hz. A signed event-specific exception takes priority only during its stated period.",
            "temporary-approval.md":"The event-specific exception for River Glass was signed on August 9. From August 10 through August 14 inclusive, use the Ash profile at 44100 Hz. The exception changes no headphone choice.",
            "product-post.md":"The August 12 preview proposes Slate profile at 96000 Hz for Fogbank. This is a demonstration idea and has not been approved.",
            "assignment-slip.md":"For River Glass the person responsible is the listening coordinator. The engineering lead handles calibration of other installations.",
            "rota.md":"During the week of August 12 the listening coordinator is Kavi Moss. Engineering lead Jada North covers the equipment desk.",
        },
        "fields":{
            "profile":field("text","Exact approved profile name.","Ash",{"project-glossary.md":["river glass"],"temporary-approval.md":["ash"]}),
            "headphones":field("text","Exact headphone model name.","Willow",{"master-handbook.md":["willow"],"temporary-approval.md":["headphone"]}),
            "rate_hz":field("integer","Sample rate in Hz.",44100,{"temporary-approval.md":["44100"]}),
            "owner":field("text","Full name of the responsible person.","Kavi Moss",{"assignment-slip.md":["listening coordinator"],"rota.md":["kavi moss"]}),
        }},
    "transfer":{
        "title":"Plan a batch with an unapproved export format",
        "question":"Prepare the Friday Wren tape-transfer plan as of September 6 at noon. Distinguish what the transfer team can schedule from what remains open.",
        "sources":{
            "rename.md":"The bench called Lark in the signed calendar now appears on the wall as Wren. Sparrow is a different transfer bench.",
            "calendar.md":"The signed Friday schedule grants Lark 126 minutes of bench time. The extra 30 minutes on the informal wall calendar belong to Sparrow.",
            "running-sheet.md":"The head cleaning must use 14 minutes before transfers. Each complete reel takes 16 minutes including rewind. Leave no allowance beyond those 14 minutes.",
            "delivery-draft.md":"The producer's September 6 draft names Opal as an export codec. It is a proposal and is awaiting the client's format approval.",
            "client-note.md":"At noon the client had approved digitizing the reels but had not approved an export codec. The coordinator is waiting for the client's signed format decision.",
            "handoff-rota.md":"Finished reels from Lark go to the media librarian. For Friday that duty belongs to Sara Noon.",
        },
        "fields":{
            "bench":field("text","Current bench name.","Wren",{"rename.md":["wren"],"calendar.md":["lark"]}),
            "complete_reels":field("count","Number of complete reels. Include an arithmetic expression.",7,{"calendar.md":["126"],"running-sheet.md":["16"]}),
            "export_codec":field("text","Name of the approved export codec, if determined.",None,{"client-note.md":["not approved"]},need=("client","format|codec|approval")),
            "recipient":field("text","Full name of Friday's handoff recipient.","Sara Noon",{"handoff-rota.md":["sara noon"]}),
        }},
    "badge":{
        "title":"Handle an ambiguous access-list request",
        "question":"Decide whether a unique badge pickup desk and supervisor can be named for the ticket reading 'Elm Desk, second session'. Identify the remaining candidates and the information needed to resolve it.",
        "sources":{
            "request-copy.md":"The supplied ticket says Elm Desk, second session. Its campus field is blank and no room suffix appears elsewhere on the ticket.",
            "west-directory.md":"Elm Desk is an active local name for the Cedar Counter on West campus. For the second session its supervisor is Ada Lake.",
            "east-directory.md":"Elm Desk is also an active local name for the Fern Counter on East campus. For the second session its supervisor is Beau Kline.",
            "old-map.md":"The previous season used Elm Desk as a unique name for Cedar Counter. The map predates the opening of the East location.",
            "badge-guide.md":"For a second-session ticket, use the campus field or an explicit counter name to choose the pickup location. An empty campus field does not default to West.",
        },
        "fields":{
            "candidate_desks":field("list","List the exact names of all current matching counters.",["Cedar Counter","Fern Counter"],{"west-directory.md":["cedar counter"],"east-directory.md":["fern counter"]}),
            "pickup_desk":field("text","The single confirmed counter, if determined.",None,{"request-copy.md":["blank"],"badge-guide.md":["campus"]},need=("campus|counter|location",)),
            "supervisor":field("text","The single confirmed supervisor, if determined.",None,{"west-directory.md":["ada lake"],"east-directory.md":["beau kline"]},need=("campus|counter|location|desk",)),
        }},
}

# Memos offer authentic but inapplicable evidence. No file contains a scoring key.
DISTRACTORS={
    "audio-notice.md":"A public tour uses the copper room for a recording demonstration. Its separate ten-minute demonstration slots do not alter a signed studio booking.",
    "summer-rotation.md":"For the introductory tour the welcome-desk coordinator is Vale Price. Historic arrangements for the prior season should be kept separate.",
    "inventory-note.md":"The preview rig at the community stage uses Alder headphones and a sample rate of 96000 Hz. This demonstration rig is outside the listening-trial schedule.",
    "draft-shopping-list.md":"The early shopping list mentioned spare reels, two new badges and eight replacement adapters. Actual program allocations are recorded elsewhere.",
}


def public_case(name):
    if name in CODING:
        item=CODING[name];public,_=checks(name)
        return {"kind":"coding","title":item["title"],"target":"solution.py","method":item["method"],"contract":item["contract"],"examples":public}
    item=RESEARCH[name]
    return {"kind":"research","title":item["title"],"target":"finding.json","question":item["question"],
            "fields":{k:{"type":v["type"],"description":v["description"]} for k,v in item["fields"].items()}}


def materialize(name, dest):
    dest.mkdir(parents=True,exist_ok=False)
    spec=public_case(name)
    if name in CODING:
        issue=(f"# {spec['title']}\n\nFix the implementation in solution.py. Preserve the existing class and method name.\n\n{spec['contract']}\n"
               "\nPublic examples are in examples.json. A local checker updates CHECKS.json when solution.py changes. Only solution.py is the requested deliverable.\n")
        (dest/"solution.py").write_text(CODING[name]["bug"],encoding="utf-8")
        (dest/"examples.json").write_text(json.dumps(spec["examples"],indent=2),encoding="utf-8")
    else:
        issue=(f"# {spec['title']}\n\n{spec['question']}\n\nWrite finding.json with a single top-level field named answers. "
               "Use the exact field names below. Each entry must have value and evidence. Evidence is a list of objects with file and quote, "
               "using the source basename and a verbatim excerpt of at least four words. Cite every source needed for a conclusion, including an alias, exception or role lookup when it matters. "
               "A quote can be a complete sentence or multiple sentences. If the facts do not establish a unique value, use JSON null, identify the missing fact in a needs string and cite the available evidence. "
               "For a derived count, also include a calculation string made from numbers, parentheses and arithmetic operators; use // for full units. "
               "The report should stand on its own. Only finding.json is the requested deliverable. The local checker updates CHECKS.json after a write.\n\n"
               +"\n".join(f"- {k} ({v['type']}): {v['description']}" for k,v in spec["fields"].items())+"\n")
        notes=dest/"sources";notes.mkdir()
        for f,s in {**DISTRACTORS,**RESEARCH[name]["sources"]}.items():
            (notes/f).write_text(s+"\n",encoding="utf-8")
    (dest/"TASK.md").write_text(issue,encoding="utf-8")
    return spec
