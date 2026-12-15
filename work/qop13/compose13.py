"""Generate auditable tables only from measured records. Text judgments are in interpretation.json."""
from paths13 import *
import statistics,grade13 as g
def table(headers,rows):
    return '\n'.join('| '+' | '.join(map(str,r))+' |'for r in [headers,['---']*len(headers),*rows])
def compose():
    long=read(OUT/'long-results.json')
    selection=read(OUT/'screen-results.json')
    diag=read(OUT/'threshold-results.json')['table']
    detail=read(OUT/'mechanism.json')
    notes=read(OUT/'interpretation.json')
    usage=read(OUT/'all-usage.json')
    stress=read(OUT/'carry-results.json')['result']
    fork=read(OUT/'fork-results.json')
    assert long['chosen']=='compact'and not long['passed']
    arms=['static2','static4','compact']
    names=dict(static2='2,048',static4='4,096',dynamic='4,096 → 2,048',compact='4,096 → 512',early='Switch at 1,024')
    lines=[]
    for k,title in [('A','Clearances'),('B','Depot')]:
        for arm in arms:
            r=long['results'][k]['measurements'][arm]
            lines.append([title,names[arm],f"{r['cold_s']:.2f} s",f"{r['prefill']:.0f}",f"{r['prose_tps']:.2f}",f"{r['follow_first_s']:.3f} s",f"{r['verified']} / {len(r['fields'])}"])
    main=table(['Archive','Batch','First text','Read tok/s','Prose tok/s','First follow-up','Record checks'],lines)
    effects=table(['Archive','Seconds saved vs 2,048','Earlier vs 2,048','Time vs 4,096','Prose vs 2,048','Prose vs 4,096','Criteria'],[
        [a,f"{d['first_s_saved']:.2f} s",f"{d['first_pct_saved']:.1f}%",f"{d['first_over_wide_pct']:+.2f}%",f"{d['output_retained_pct']-100:+.1f}%",f"{d['output_vs_wide_pct']:+.1f}%",f"{sum(v['tests'].values())} / 6"]for a,v in long['results'].items()for d in [v['effect']]])
    mech=table(['Archive','Setting','Expert slots, read → reply','Expert hits','Drafts accepted','Count tok/s','Timed requests'],[
        [a,names[k],f"{p['slots_in']:,} → {p['slots_out']:,}",f"{m['prose']['hit_pct']:.1f}%",f"{m['prose']['accepted']} / {m['prose']['draft']}",f"{m['count']['tps']:.1f}",f"{m['all_user_turns']['s']:.2f} s"] for a in 'AB'for k in arms for p in [long['results'][a]['measurements'][k]]for m in [detail[a+'-'+k]]])
    transfers=table(['Archive','Expand','Shrink','Pool work','Scratch work','Sync and clear','Scratch released','Expert storage gained'],[
        [a,*(f'{m[k]:.1f} ms'for k in ['setup_ms','restore_ms','pool_ms','work_ms','sync_ms']),f"{m['released']:.1f} MiB",f"{m['to_experts']:.1f} MiB"]for a in 'AB'for m in [detail[a+'-compact']['change']]])
    screen=table(['Setting','First text','Write tok/s','Smallest slot recovery','Estimated time','Checks'],[
        [names[k],f"{p['median_first']:.2f} s",f"{p['median_write']:.2f}",p['min_recovered']or'—',f"{p['score_s']:.2f} s",f"{p['npass']}/{p['n']}"]for k in ['static2','static4','dynamic','compact']for p in [selection['table'][k]]])
    cutoff=table(['Setting','1,024–3,071 mean','3,071','3,072','Right ID','Exact reply','Switches'],[
        [('Switch at 3,072'if k=='compact'else names[k]),f"{v['mid_s']:.3f} s",f"{v['by_n']['3071']:.3f} s",f"{v['by_n']['3072']:.3f} s",f"{v['correct']}/16",f"{v['exact']}/16",v['switches']]for k in arms+['early']for v in [diag[k]]])
    verdict=lambda u,v:'Both right'if u and v else 'Sum only'if u else 'Site only'if v else 'Both missed'
    updates=table(['Start','Reused','Added','Peak tokens','Update first text','Switch pairs','Record checks','First sum and site','Revised sum and site'],[
        [f'{n:,}',f"{x['cached']:,}",f"{x['n']:,}",f"{m['peak']:,}",f"{x['first']:.2f} s",m['switches'],f"{sum(m['facts'].values())}/4",verdict(*m['original'].values()),verdict(*m['amended'].values())]for n in (131072,4096)for m in [stress['repeat'+str(n)]]for x in [m['update']]])
    replay=table(['Exact shared input','Tokens','4,096 → 512','4,096'],[[label,f"{v['compact']['tokens']:,}",*(verdict(v[k]['sum_ok'],v[k]['site_ok'])for k in ['compact','static4'])]for j,label in [('frozen-full','Full failed history'),('frozen-small','Same history, 4K archive'),('control-small','Alternative history, 4K archive'),('source-lines','Three signed lines alone')]for v in [fork[j]]])
    return f"""# One 8 GB GPU, two memory layouts

December 13, 2026 · Desktop RTX 4060 · [Explore the measured replies](explorer.html) · [Primary results](long-results.json) · [Initial plan](long-design.json)

**{notes['intro']}** {notes['decision']}

## The two long documents

{main}

{effects}

A positive time difference in the fourth column means the dynamic setting started later. Each row compares the switch with both static configurations on one archive. The target was first text within 5% of static 4,096 and at least 10% sooner than static 2,048, at least 95% of the smaller configuration’s prose speed, recovery of 250 or more slots, prefix reuse on every continuation and no missing factual check that either control got right. Both documents had to pass.

**A · Clearances.** {notes['A']} The signed codes were EMBER-714, TULIP-528 and KITE-963. The correct sum is 2,205. Hawthorn Pier held the largest suffix, 963. The model had no calculator and separate thinking was off. The check grades the facts. It does not award or require perfect formatting.

**B · Depot.** {notes['B']} A signed amendment replaced MEADOW-305 with MEADOW-716. STARLING-308 and RIDGE-419 remained in force. Drafts proposing STARLING-114 and RIDGE-771 were ineffective. I checked the initial site-to-code order and the retired value against the source separately from the automated substring checks.

First visible text is elapsed client time to nonblank streamed content. It includes the changes in allocation. The first follow-up continues the same slot. Prose speed divides the total generated tokens in the initial and longer writing requests by their total measured decode seconds. These requests stop at 160 and 384 generated tokens respectively or earlier if finished. The written reports can end mid-sentence. Their writing rate is measurable, their completeness is outside this grade. The five record checks cover two synthetic archives and include the calculation. They are not five independent projects.

## How the prototype works

Ordinary serving reserves temporary input space even during generation. The isolated build starts with a 512-token workspace, leaving room for more experts. For at least 3,072 **uncached** tokens, it synchronizes GPU work, clears captured graphs that could reference old addresses, shrinks the expert cache and expands the workspace to 4,096. After reading the prompt it reverses the changes before generation. On a small follow-up it skips both moves. The 512 number describes temporary reading space. It imposes no 512-token limit on the answer or the conversation.

{mech}

{transfers}

Expansion plus contraction is the total transition time. Pool work, workspace changes and synchronization partition it. The cost of any subsequent graph capture remains in the end-to-end timing. The workspace shrank by 928 MiB. Expert allocation also uses available headroom and rounded pool sizes, so the two byte changes can differ. Expert slots store frequently used weights. The router still selects eight experts plus a shared expert. The table shows measured GPU hits and speculative draft acceptance across both prose requests. Counting is listed separately as a predictable control. Timed requests sum all foreground turns except the primer, including the count. Actual outputs and lengths varied.

The switch preserves the same full context allocation, KV and recurrent state, draft head and token history. Identity checks cover selected pointers and positions. The functional tests check reused tokens, answers and revisions. They cannot establish bitwise equality of every internal value. The implementation targets one CUDA text slot with the pinned model, no external draft model, no adapters, no visual input, and no parked sessions. On a device error during reallocation the worker refuses further prefills until a fresh load. We tested a forced retry and forced margin failure, not actual memory exhaustion. The 512 MiB target for reserve is used to budget a change. It is not a guarantee of free memory after allocation or during other activity.

## Why this candidate was selected

{screen}

The screen used the median of two 32,768-token reads, a cached continuation and shorter revision checks. The estimated time adds the median prefill time to 1,024 divided by the measured median answer rate. The actual initial replies were capped at 160 tokens. The two dynamic candidates each passed five transitions and all ten task checks. A fixed 512-slot control compared the installed release, an unmodified rebuild and the experimental build with switching disabled. Their three request and reply hashes matched. That limited control does not imply identical replies under adaptive placement.

The first prototype fell back on two of five eligible switches. After shrinking the pool it saw less free VRAM than required. It preserved the short path and both raw records. The revised version budgets another 64 MiB before the resize, measures the result, permits one more cut for a measured shortage plus 96 MiB and falls back if needed. All four screen settings were rerun on that revision. The long comparison used the same revised executable with switching on or off, adaptive placement and fresh process profiles.

## Where shorter reads could get slower

{cutoff}

{notes['size']}

This diagnostic ran two synthetic kiosk updates per length in opposite orders, with eight lengths. The mean covers ten requests, while the two accuracy columns cover all sixteen. Within a pass, the 3,071 and 3,072 inputs differed by one neutral token. Dynamic settings here both use a 512-token workspace between reads. [Size design](threshold-design.json) · [Per-request measurements](threshold-results.json)

## Can Qwen switch again with a full conversation?

{updates}

{notes['carry']} The new signed amendment V18 replaced TULIP-528 with FROST-982. The other codes remained in force. The correct revised sum is 2,659 and the largest code belongs to Linden Ridge. This exploratory test uses a separate run on each length. Its replies do not change the primary grade. [Append design](carry-design.json) · [Append evidence](carry.json)

## Why the arithmetic miss needs a separate test

{replay}

{notes['fork']} The two primary runs started from the same document but wrote different intermediate replies. In the replay both builds receive the same saved bytes within a row. The first row reconstructs the entire request from the dynamic miss, verified by SHA-256. Each replay reads its full input from an empty slot. That changes the computation relative to a cached conversation. The small versions keep prior replies while replacing the source with its 4K version. The last row contains only the three signed lines and the same arithmetic question. [Replay design](fork-design.json) · [Actual answers](fork-results.json)

**A separate CPU check localized an error.** In three A trials and the two repeat sessions before and after the update, Qwen gave the correct sum and largest site together once in seven attempts. An offline routine extracted the three codes from the model’s prior site list or the explicitly ordered reply, added the suffixes and selected the associated site. The resulting seven pairs agreed with the independently checked source keys. This is a post-hoc diagnostic on two related operations. The checker knows the expected structure and site order, and cannot establish that an arbitrary record was authoritative. It gave no information back to Qwen. A live test needs unrelated tasks, missing and ambiguous inputs, and a way to recognize when calculation is warranted. [Independent calculation check](calculation-check.json)

## Decision and limits

{notes['next']}

This was a live, server-level engineering test on the local desktop. It used the original SC117 abliterated UD-IQ4_XS language weights, 135,168 positions, Q8 KV, eight CPU workers, MTP 1, temperature zero, a fixed seed and no separate thinking. Cold refers to an erased prompt slot with an already loaded model. The two long documents were run in opposing static orders with the candidate in the middle. A is the previous synthetic control. B uses 3,401 new inventory entries plus signed records and drafts. Both initial inputs rendered to exactly 131,072 tokens. Startup, tokenization during fixture construction, test resets and restoration of the daily model are outside the reported request times.

One run per primary cell leaves substantial uncertainty from changes in placement, free VRAM, draft acceptance, numerical differences, temperature and generated text. The unmodified 2,048 setting in this comparison uses the same benchmark launch conditions as the others. The full Desktop app, images, concurrent work, normal parked slots and the laptop need their own tests. No weights, drivers, clocks, firmware or ordinary app settings changed. No paid inference or training was used.

**Evidence.** {usage['total']} measured calls include primers, controls, diagnostics and the superseded prototype. Ordinary model reload calls and fixture tokenization are outside this number. [Counts](all-usage.json) · [Main request table](comparison.csv) · [Phase memory and draft measurements](mechanism.json) · [Primary records](long.json) · [Revised screen](revised.json) · [Earlier partial screen](screen.json) · [Source changes](flex.patch) · [Build](flex-build.json). For the offline check use the research kit alongside this report.

Uses RustingStrata by Vasyl Trefilov. The original author is Vasyl Trefilov. The experimental changes add switching, timing, state checks and pressure fallback. The patches remain under the [original license and copyright](LICENSE.md).
"""
if __name__=='__main__':
    (OUT/'report.md').write_bytes(compose().encode())
