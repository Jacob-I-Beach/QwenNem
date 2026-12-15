"""Measured tables and explicit separation of decisions, costs, and coverage."""
from paths14 import *
import judge14 as j
NAME={'static2':'Static 2,048','static4':'Static 4,096','mid':'2,048 full','midpart':'2,048 partial','low':'512 full','lowpart':'512 partial',
      'direct':'Direct','extra':'Extra High','optional':'Direct + tools','extra_tools':'Extra High + tools','review':'Draft reviewed','checked':'Guided check'}
def table(head,rows):return '\n'.join('| '+' | '.join(map(str,x))+' |'for x in [head,['---']*len(head),*rows])
def summarize():
    q=read(OUT/'screen-results.json')
    a=read(OUT/'archive-results.json')
    scores=read(OUT/'verification-results.json')
    r=read(OUT/'review.json')
    job=read(OUT/'verification.json')
    in_order=['static2','static4','low','lowpart','mid','midpart']
    main=table(['Setting','Start 1–3K','Start 32K','Prose tok/s','Switches','Median switch','Uploads','Elapsed'],
        [[NAME[key],f"{t['mid_first']:.2f} s",f"{t['cold_s']:.2f} s",f"{t['decode']:.2f}",t['switches'],f"{t['med_ms']:.1f} ms"if t['med_ms'] else '—',f"{t['host_gib']:.2f} GiB"if t['switches']else'—',f"{t['wall']:.2f} s"]for key in in_order for t in [q['table'][key]]])
    archived=table(['Configuration','First text','Next text','Reused at revision','Revision begins','Handover tok/s','Whole chat','Mechanical','Facts after review'],
        [[NAME[k],f"{p['first']:.2f} s",f"{p['warm']:.2f} s",f"{p['cached']:,}",f"{p['append']:.2f} s",f"{p['speed']:.2f}",f"{p['total']:.2f} s",f"{p['passed']}/4",str(sum(r['facts'][k]))+'/4']for k in ['static2','static4',a['mode']]for p in [a['table'][k]]])
    grades=table(['Method','Delivered','Exact form','Within 32 s','Elapsed','Tools','Correct/min'],
        [[NAME[k],f"{v['correct']}/16",v['strict'],v['within'],f"{v['seconds']:.1f} s",v['calls'],f"{v['per_minute']:.2f}"]for k in j.ARMS for v in [scores['table'][k]]])
    goals=table(['Method','Numbers / 8','Records / 2','Code / 2','Ask / 2','Literal / 2','Self-contained / 14'],[
        [NAME[k],*(v['by_goal'][x]for x in ('compute','read','test','ask','answer')),v['correct']-v['by_goal']['read']]for k in j.ARMS for v in [scores['table'][k]]])
    delta=table(['Change','Newly passed','Previously passed, now missed'],[[NAME[k.split('-')[0]]+' → '+NAME[k.split('-')[1]],', '.join(v['gain'])or'—',', '.join(v['loss'])or'—']for k,v in scores['deltas'].items()])
    calls=table(['Policy','Calculation tasks','File tasks','Patch tasks','Choice tasks','Copy tasks','Failed operations'],[
        [NAME[k],*(v['used'][x]for x in ('compute','read','test','ask','answer')),v['errors']]for k in ['optional','extra_tools']for v in [scores['table'][k]]])
    archive=read(OUT/'archive.json')['conditions'];n=q['chosen']
    events=[v for v in archive[n]['events'] if v['event']=='out']
    turns=a['table'][n]['turns']
    records=sum(len(v['calls'])for t in job.values()for v in t.values())
    total=sum(len(q['ledger'])for group in ('pilot','screen','archive','judgment','follow','joint','withdrawal')for q in read(OUT/(group+'.json'))['conditions'].values())
    audit=table(['Setting','Correct content','Mechanical delivery','Content on self-contained / 14','Wrong or incomplete'],[
        [NAME[k],x['core'],x['delivered'],x['self_contained'],', '.join(x['missed'])or'—']for k,x in r['reviewed'].items()])
    joint=read(OUT/'joint-results.json')
    small=table(['Extra High','Numeric / 6','All / 8','Within 32 s','Tool executions','Used linked tool','Total seconds'],[
        [k,z['numbers'],z['ok'],z['timely'],z['calls'],z['linked'],f"{z['wall']:.1f}"]for k,z in joint.items()])
    follow=read(OUT/'follow-replies.json')
    def fmt(z):
        return ' / '.join(str(v['calls'][0]['input'])for v in z['turns'])
    replay=table(['Ledger condition','Prompt tokens by turn','Sum tools','Revision tools','Time'],[
        [k,fmt(z),len(z['turns'][0]['events']),len(z['turns'][1]['events'])if len(z['turns'])>1 else '—',f"{z['wall']:.1f} s"]for k,z in follow.items()])
    verdict='Passed'if all(a['tests'].values())else'Missed'
    return f"""# Adaptive GPU memory and matched verification

December 13, 2026 · 8 GB RTX 4060 · [Offline dashboard](explorer.html) · [Mechanical results](verification-results.json) · [Review notes](review.json)

**{r['intro']}** {r['decision']}

## How the software changed

The previous prototype freed temporary input memory after a large read. Resizing its expert cache meant rebuilding the whole set from host memory. This revision plans exactly the same pool capacities and frequency ranking for a given budget and history. It replaces one allocation at a time, copies overlapping slots directly on the GPU, and uploads additions from RAM. An identical pool can stay in place. This is partial **refill**. It still allocates new buffers for changed pools and copies many slots. It does not pin a permanent group at fixed addresses. A headroom check can fall back to a full refill. The ordinary engine and its files are untouched.

The readback pilot compared 15,024,979,968 bytes of gate, up and down matrices to the original tensors, including forced fallback. It checked the device tables and owner-to-slot map. The installed release, previous patch and new patch with switching disabled gave byte-identical replies on three inputs with placement fixed at 512 slots. That diagnostic is separate from all timed comparisons. CUDA synchronization and graph invalidation remain in the switching path. No firmware, driver, clock or weight change was used. [Patch](delta.patch) · [Build](delta-build.json) · [Pilot](pilot.json)

## Six matched memory settings

{main}

Both adaptive policies use 4,096 for wide reads. With 512 ready the trigger is 1,024 new tokens. With 2,048 ready the trigger is 2,049. Those two standby policies change both the threshold and the workspace. Each policy has a full and partial refill control. All four adaptive arms generated the same total count of 546 tokens across the 19 measured requests. Their exact replies could differ. The uploads column counts expert-slot bytes transferred from RAM during resizes only. Static configurations still move other data. The 1–3K column averages the ten 1,024 to 3,071 token cases. Prose combines two measured decode intervals. Time includes all 19 requests except the warm-up.

{r['memory']}

Partial refill was faster in {q['comparisons']['low']['quicker']} of 15 switch pairs at 512 and {q['comparisons']['mid']['quicker']} of 9 at 2,048. The respective median paired switch savings were {q['comparisons']['low']['paired_ms']:.1f} and {q['comparisons']['mid']['paired_ms']:.1f} milliseconds. At 2,048 the sum of switch times fell by 1.12 seconds, while measured generation cost rose 1.26 seconds. At 512, the partial version accepted 101 of 131 proposed tokens on the writing turn versus 116 of 131 for full refill. This is an observed difference, not a causal attribution. The difference in the two end-to-end savings was {q['interaction']:.2f} seconds in favor of the 2,048 standby pairing. {r['caution']}

Each process started with a fresh placement profile. Sixteen short requests per setting include eight lengths in two orders with signed and unsigned changes, followed by a 32K read, a follow-up and writing. All six settings passed 18/18 factual checks. The short records and archive are development controls. Actual free memory, draft behavior, CPU work and answer text can vary. There is only one process per setting and no paired distribution over independent desktops. [Selection plan](screen-plan.json) · [Per-request comparisons](screen-results.json)

## One new 131,072-token theatre ledger

{archived}

{r['archive']}

The authorized amounts were 437, 816 and 528, totaling 1,781. Maple Gallery was largest. The signed late change replaced 437 with 712, for a revised 2,056. The correct historical answer includes 654 and XR-68. This test uses one fresh file with 3,737 routine records plus the conflicting entries. Each method generated its own intervening answers. The scripted request texts match but follow-up contexts can differ. Separate thinking and tools were off.

The partial mode switched {len(events)} times into the large reading mode and back. It restored {', '.join(str(e['slots']-e['slots0']) for e in events)} expert slots respectively. The final follow-up reused {turns[-1]['cache']:,} tokens. {verdict} the full predeclared mechanical gate. The timing limits require first text within 5% of 4,096, at least 10% ahead of 2,048 and handover speed at least 95% of 2,048. A separate review addresses factual equivalents and never replaces the mechanical result. [Long design](archive-design.json) · [Raw replies](archive.json) · [Gate and timings](archive-results.json)

## Matched verification on fresh work

{grades}

{goals}

{r['agent']}

{audit}

This secondary review looks at the answer the user would have to rely on. Extra text is allowed if it leaves a single consistent core answer. Two direct answers gave an incorrect opening and a conflicting correct value later. Those still count as failed handoffs. Some successful questions included unnecessary commitments about future actions or lasting preferences. The review covers core decisions, not every volunteered detail.

{calls}

These columns count tasks where Qwen chose at least one tool, grouped by type of request. Tool operations can be more numerous. The guided arm used preselected evidence, including plausible alternative computations. It gets no credit for choosing tools. The two file questions require one real recorded read each. An unaided model can correctly report missing access and still have no delivered file answer.

{delta}

{r['review']}

The independent check and plain review start with identical direct drafts on 12 applicable tasks. On two private choices and two literal answers both keep the original direct response. The weighted totals charge each strategy for the initial draft, including on inherited cases. They must not be added together as actual lab time. The 96 method-by-request outcomes represent 16 synthetic tasks, {records} verification model calls and overlapping variants. The strict column includes a question check for private choices. The timed column requires mechanical delivery within 32 seconds and 1,280 generated tokens. An in-flight call was allowed to finish for inspection. The Extra High request setting was explicit, with at most 760 thinking tokens in one call. Simple task grading prioritizes the requested form. The mechanical score does not check every side claim. {r['grading']}

The study used the original server executable with a private, read-only set of three native function tools. It could calculate bounded expressions, read the fixture record for the current project, and execute two existing patch candidates on fixed tests. No general shell access or arbitrary model-written code ran. The engine’s exposed thought text was discarded and only its character count retained. This isolates decisions under controlled evidence. It is not an end-to-end Qwen Desktop, personal history or external benchmark comparison. [Design](verification-plan.json) · [Calls and visible replies](verification.json) · [Case review](review.json)

## Did Qwen use a calculator on the 128K error?

{replay}

{r['follow']}

Each replay starts with the same correct three-row answer produced on the long project. The long input preserves the complete initial user record and adds tool schemas. The short inputs include the six decision-bearing lines and both edits selected by the researcher. Their faster reading cost presumes a successful selector. Each variant continues from its own answer to the first arithmetic request, so the later histories can differ. These are exploratory replays on a known failure. [Follow-up design](follow-plan.json) · [Visible replies](follow-replies.json)

## Does a tool that keeps labels with numbers help?

{small}

{r['joint']}

The three settings have the same core tools. The reminder adds one sentence about checking every requested result. The linked variant adds one optional function that returns the total, maximum and all tied labels for the supplied rows. It cannot decide which revision is authoritative. Six numeric cases include two ties. Two additional cases test simple copying and a personal choice. The study was authored in response to the first experiment. It is development evidence from the same general problem family. [Additional design](joint-plan.json) · [Actual attempts](joint-answers.json)

### Follow-up with the direct policy and tool withdrawal

{r['withdrawal']}

[Protocol](withdrawal-plan.json) · [Replies and tool use](withdrawal-answers.json). The original Extra High tool-enabled comparison comes from an earlier process. The direct transfer was chosen after inspecting other results, so this is a development check on exposed material.

## Decision

{r['next']}

The [11 teaching candidates](teaching-candidates.json) link visible student decisions to source observations, verified alternatives and a proposed change of premise. Treat them as AI-authored development examples. They are neither reference-model wins nor blind human comparisons. Different capabilities between runs remain explicit. No example was trained into the daily model.

{total} logged benchmark requests across the finished groups include warm-ups and diagnostic controls. Fixture tokenization and restoration of the daily model are excluded. {r['transport']} No rental was used. The separate laptop, other workloads, long natural projects and the full desktop agent remain untested here. The companion research kit contains a standalone CPU verifier and measured inputs. The local research code targets a single text slot, eight CPU workers, Q8 KV, MTP 1, 135,168 positions and the installed SC117 UD-IQ4_XS weights.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov, original author. Modifications cover temporary workspace sizing, partial expert refilling, slot and byte verification, resource checks and telemetry. The modified RustingStrata code and patches retain the [original license](LICENSE.md).
"""
if __name__=='__main__':(OUT/'report.md').write_bytes(summarize().encode())
