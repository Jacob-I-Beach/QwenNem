from paths16 import *
LABELS={'noop':'No-op','direction':'Randomized','learned':'Learned','stock':'Release'}
def table(head,rows):return '\n'.join('| '+' | '.join(map(str,x))+' |'for x in [head,['---']*len(head),*rows])
def run():
    n=read(OUT/'notes.json')
    d=read(OUT/'validation.json')
    fits=read(OUT/'fits.json')
    vals=table(['Edit','Blocks','Factor values','Calibration loss','Development loss','Right over foil','Both / 16','Top / 32'],[
       [k,', '.join(map(str,fits[k]['dimensions']['layers']))if k in fits else'—',format(fits[k]['coefficients'],',')if k in fits else'—',f"{v['calibration']['loss']:.3f}",f"{v['dev']['loss']:.3f}",v['dev']['ranked'],v['dev']['pairs'],v['dev']['top']]for k,v in d.items()])
    rows=[];aux=[]
    for mode,title in [('answers','Adaptive'),('fixed','Fixed'),('repeat','Shuffled')]:
        r=read(OUT/(mode+'-results.json'))
        for arm in ('stock','noop','learned','direction'):
            if arm not in r['table']:continue
            cell=r['table'][arm];t=cell if mode=='repeat'else cell['transfer']
            info=read(OUT/(mode+'-'+arm+'.json'))
            rows.append([title,LABELS[arm],info['config']['slots'],t['correct'],t['both'],t['by_task']['quantity'],t['by_task']['decision'],t['caps'],f"{t['seconds']:.1f} s"])
            if mode!='repeat':aux.append([title,LABELS[arm],cell['format']['correct'],cell['retention']['correct'],r['reading'][arm]['leading'],t['literal']])
    results=table(['Cache','Model','Boot slots','Delivered / 64','Both / 32','Qty / 32','Choices / 32','Capped','Time'],rows)
    supp=table(['Cache','Model','New forms / 12','Retention / 16','Lead / 64','Literal / 64'],aux)
    scores=read(OUT/'ablation-results.json')['scores']
    rows=[]
    for target,values in scores.items():
        for test,x in values.items():
            rows.append([target,test,f"{x['mean']:+.3f}",f"{x['median']:+.3f}",f"{x['group1']:+.3f}",f"{x['group2']:+.3f}",x['positive']])
    eff=table(['Edited readout','Prompts scored','Mean','Median','Group 1','Group 2','Positive / 16'],rows)
    controls=read(OUT/'axis-checks.json')
    axes=table(['Prompts','Type','Block 24 ordered','Block 39 ordered','Word-position control','Block 24 alone','Both alone'],[
       [sample,k,x['block24']['ordered'],x['block39']['ordered'],x['position_words']['ordered'],x['block24']['single'],x['block24']['complete_pairs']]for sample,v in controls.items()for k,x in v.items()])
    arm=read(OUT/'pick.json')['model']
    return f"""# Can a small change to Qwen’s shared experts improve reasoning?

December 13, 2026 · RTX 4060 8 GB · [Interactive comparisons](explorer.html) · [Methods and controls](methods.md) · [Machine-readable plan](plan.json)

**{n['intro']}** Keep the original SC117 abliterated IQ4_XS model selected. No training data was uploaded and no GPU rental was used.

## The result that almost looked like a breakthrough

{results}

{n['answers']} {n['fixed']} {n['repeat']}

Each row is the same set of 64 short requests. Both means the model delivered both members of a pair in which the correct answer changes. Quantity and choice are disjoint halves of that set. Capped answers reached the 64-token limit and fail delivery. Time sums all 64 foreground calls, excluding server startup and slot resets. A complete attempt is one generation, with no user assistance or retry inside it. The runs reuse the same cases. The 11 conditions do not multiply the number of independent examples.

The first adaptive result met the original seven screening criteria. It improved 11 handoffs and lost two. Reading those changed replies shows why that number needs care. In six gains, the old text already contained the right value or choice with unrequested commentary. Two stopped before settling on a number. Three opened with a different answer, including one cut short. One of the two losses changed a correct value to a wrong one, while the other supplied the correct choice with extra words. [Read all thirteen changes](review.json)

The remaining controlled gain is instructive. A scoreboard displayed four points, already including a two-point bonus. With fixed expert placement the release, no-op and randomized models gave six, and the learned one gave four. The same case flipped against the learned model relative to no-op under the shuffled adaptive order. This example cannot establish a learned general rule.

### What else changed?

{supp}

Lead counts a correct numeric or A/B token near the start, even if an explanation or a contradiction follows. Literal requires exactly the requested text. The main delivery grade accepts limited edge formatting but no additional content. Format transfer changes the output vocabulary or number length. Retention is a small control bank. None of these numbers is a broad language-model benchmark.

{n['interpret']} Cache size, which experts run on CPU or GPU, draft decisions, generated text and process history can all change. The fixed setting also uses fewer slots, so it does not isolate just the adaptation algorithm. Equal prompts and temperature zero were insufficient to guarantee identical outputs in the adaptive runs. The 16-family bootstrap intervals in the raw results describe resampling those families within one run. They do not include variation between restarts.

[First adaptive responses](answers-results.json) · [Fixed comparison](fixed-results.json) · [Order sensitivity](repeat-results.json) · [Recorded interruption and recovery](fixed-recovery.json)

## What was actually trained?

The prior three experiments each fitted one final output-mixing projection. This study used a new measurement engine to read shared-expert states at eight depths. It trained four low-rank weight changes in blocks 35, 37, 38 and 39, exported them as real Q8_0 tensors, and loaded them into isolated CUDA processes. Original weights stayed read-only. The approximation is local to the observed states, so it avoids full-model backpropagation. All candidate selection and actual response comparisons use the native recomputed model.

{vals}

{n['training']} The model selected by the prespecified ranking was **{arm}**. Calibration loss here is the measured mean two-token preference loss on 16 positions already used in fitting. Development is a different 32 positions. A token can outrank the selected alternative and still be less likely than a third token. The stock and no-op generated identical answers on all 92 fixed-position requests. The randomized control changed the selected matrix by essentially the same norm while disrupting the learned direction. The [development diagnostics](validation.json) include the correlation between the estimated and measured changes. The actual trained factors and Q8 measurements are in the research package.

The estimates were useful for predicting how far a token score would move. On the 32 development probes the selected layer-39 change had a correlation of {d['contrast']['development_agreement']['pearson']:.4f} between predicted and measured shifts. That says little about whether the change was helpful. On 64 new forced comparisons, the no-op and learned models favored the intended token over its alternative 47 times each and made it the top token 19 times each. The learned version improved one preference and damaged another. [Position-level results](token-results.json)

## What was visible inside the model?

{axes}

Ordered columns count pairs out of 16. Alone counts single classifications out of 32 using the training-set threshold. Both alone requires two independent correct classifications in a pair. Quantity uses the inputs to the shared down projection. Decision uses the input to the feed-forward stage. The decision direction distinguishes the two authored states, typically open versus settled. Pair order can be highly informative while an individual prompt remains hard to classify. These measurements use the starting model without teaching it the new weights.

{n['probe']} In the follow-up, reversing the labels by whole training family gave an equal or better ordering in 4 of 256 assignments for quantities and 49 of 256 for decisions. These are sensitivity checks on a small number of related templates, not a universal discovery or an adjusted significance test. [Original readouts](representation.json) · [Equal-length pairs](counter-results.json) · [Simple controls](axis-checks.json)

## Does changing the signal affect the answer?

{n['causal']}

{eff}

These are signed first-token margin contrasts in logit units. For each prompt we take the add-minus-subtract change on the learned axis, then subtract the same difference on the orthogonal control. We average both prompts per pair. Positive means the change favors the expected first token relative to the competing token. Group 1 and group 2 are timeline and binding for quantities, booking and layout for decisions. The off-task rows test whether changing a direction also affects another problem type. The result is specific to one branch. It does not test deletion of a concept from the entire network.

[Readout protocol](counter-plan.json) · [Ablation plan and actual perturbation sizes](ablation-plan.json) · [Direct intervention evidence](ablation-results.json)

## Research decision

{n['next']}

{n['legacy']}

The tests used short, synthetic prompts with separate thinking and external tools disabled. No automated preference score is counted as human feedback. They do not compare this candidate directly with GPT-5.x, Opus 4.x, another base model or the laptop. The complete methods distinguish prompt families, alternate histories, hardware controls and sampling limitations.

Uses RustingStrata by Vasyl Trefilov. Original author Vasyl Trefilov, copyright 2026. The experimental software adds selected activation readback and restricted tensor binding. Its patches retain the [upstream license](LICENSE.md). Modified weight blocks derive from the recorded SC117 release and retain the accompanying [model license](Qwen-license.txt).
"""
if __name__=='__main__':(OUT/'report.md').write_bytes(run().encode())
