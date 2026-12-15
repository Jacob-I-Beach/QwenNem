"""Render the research report and figures from saved measurements (Windows typography)."""
from io import BytesIO
from pathlib import Path
import argparse
import json
import math
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import numpy as np
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from corpus import ROOT,RESULT


def load(n): return json.loads((RESULT/n).read_text(encoding='utf-8'))
def pct(x): return f'{100*x:.1f}%'
def pp(x): return f'{100*x:+.1f}'
def interval(x): return f'{pp(x[0])} pp [{pp(x[1])}, {pp(x[2])}]'
def ci_only(x): return f'[{pp(x[1])}, {pp(x[2])}]'
def link(title,url): return f'<link href="{url}" color="#116B66"><u>{escape(title)}</u></link>'


S=load('selection-results.json'); P=load('packing-summary.json'); Q=load('readers-summary.json'); G=load('growth-summary.json'); C=load('cache-summary.json'); U=load('signed-summary.json'); A=load('locality-summary.json'); B=load('successor-summary.json'); K=load('contrast-summary.json'); L=load('length-summary.json'); E=load('eviction-audit.json'); M=load('memory-readers.json'); N=load('packing-readers.json')
LIT=json.loads((ROOT/'literature.json').read_text(encoding='utf-8')); refs={x['name']:x['url'] for x in LIT}
def cite(name,label=None): return link(label or name,refs[name])
HEADER='#172C37'; BODY='#243940'; DIM='#4A6069'; TEAL='#076E64'; RED='#A34830'; EDGE='#CCDAD9'
W,H=612,792; X=44; CW=W-2*X


def figures():
    target=RESULT/'figures'; target.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(7.15,1.85)); ys=[3,2,1,0]
    comparisons=[S['mem']['policies']['gain']['vs_medium'],P['mem']['gain_minus_nested'],S['music']['policies']['gain']['vs_medium'],P['music']['gain_minus_nested']]
    for i,(y,raw) in enumerate(zip(ys,comparisons)):
        point,lo,hi=100*np.array(raw); col=TEAL if i<2 else RED
        ax.errorbar([point],[y],xerr=[[point-lo],[hi-point]],fmt='o',markersize=5,color=col,elinewidth=1.6,capsize=3)
    ax.axvline(0,color='#637983',lw=.8,ls='--'); ax.set_yticks(ys,['Conversation / repack','Conversation / append','Multi-hop / repack','Multi-hop / append'])
    ax.set_xlim(-12,15); ax.set_xlabel('Learned allocation minus fixed 768-token policy (percentage points)'); ax.grid(axis='x',color='#E1E7E6'); ax.set_ylim(-.6,3.6); ax.set_axisbelow(True); fig.subplots_adjust(left=.263,right=.98,top=.96,bottom=.27)
    fig.savefig(target/'coverage.png',dpi=190); plt.close(fig)
    growth=[json.loads(l) for l in (RESULT/'growth-cache.jsonl').read_text(encoding='utf-8').splitlines()]; tab={(r['id'],r['condition']):r for r in growth}; ids=sorted({r['id'] for r in growth}); fig,axes=plt.subplots(1,2,figsize=(7.15,2.15),sharey=True)
    for ax,state in zip(axes,['fresh','warm']):
        timings=np.array([[tab[i,f'{k}_{state}']['timings']['prompt_ms'] for k in ['medium','nested']] for i in ids]);
        for v in timings: ax.plot([0,1],v,color='#7BA7A4',alpha=.32,lw=.7)
        ax.plot([0,1],np.median(timings,axis=0),'o-',color=TEAL,lw=2.5,ms=4); ax.set_xticks([0,1],['Repack','Append']); ax.set_xlim(-.2,1.2); ax.set_title('Fresh prompt' if state=='fresh' else 'Small prefix cached',size=10); ax.grid(axis='y',color='#E1E7E6',lw=.6)
    axes[0].set_ylabel('Prompt evaluation (ms)'); fig.subplots_adjust(left=.11,right=.98,bottom=.16,top=.86,wspace=.15); fig.savefig(target/'cache.png',dpi=190); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.15,2.1)); order=['plain','sham','rowwise','paired']; x=np.arange(4)
    for j in range(5):
        v=[K['arms'][m]['scores'][j]*100 for m in order]; col=('#888DAD','#B66B41','#558D7E','#9D757E','#617F9C')[j]; ax.plot(x,v,lw=.85,alpha=.65,color=col);ax.scatter(x,v,s=13,alpha=.9,color=col)
    ax.scatter(x,[100*K['arms'][m]['median'] for m in order],color=HEADER,s=54,marker='_',linewidths=2.8,zorder=4,label='Median'); ax.axhline(25,color='#809297',lw=.8,ls='--'); ax.text(0.02,26.5,'Four-choice chance',size=8,color=DIM)
    ax.set_xticks(x,['LM only','Sham pairs','Per-row loss','Genuine pairs']); ax.set_xlim(-.2,3.24); ax.set_ylabel('Worst-layout accuracy (%)'); ax.set_ylim(-3,60); ax.grid(axis='y',color='#E5EBEA',lw=.6); ax.legend(loc='upper left',frameon=False,fontsize=8); fig.subplots_adjust(left=.11,right=.95,bottom=.17,top=.97); fig.savefig(target/'training.png',dpi=190); plt.close(fig)


class Paper:
    def __init__(self,out):
        for name,fn in [('Body','segoeui.ttf'),('Strong','segoeuib.ttf'),('Serif','georgia.ttf')]:
            pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/fn)))
        pdfmetrics.registerFontFamily('Body',normal='Body',bold='Strong',italic='Body',boldItalic='Strong')
        self.c=Canvas(str(out),pagesize=(W,H),pageCompression=1); self.c.setTitle('What additional evidence buys'); self.c.setAuthor('Independent language-model research'); self.n=0; self.y=0

    def para(self,txt,size=10.65,leading=14.8,gap=8,font='Body',color=BODY):
        sty=ParagraphStyle('r',fontName=font,fontSize=size,leading=leading,textColor=colors.HexColor(color))
        p=Paragraph(txt,sty); _,h=p.wrap(CW,H); p.drawOn(self.c,X,self.y-h); self.y-=h+gap

    def page(self,section,title,deck):
        self.n+=1; self.y=H-54; self.c.setFont('Strong',9); self.c.setFillColor(colors.HexColor(TEAL)); self.c.drawString(X,H-34,section.upper());
        self.para(title,25.1,29,9,'Serif',HEADER); self.para(deck,11.25,15.6,12,'Body',DIM)

    def sub(self,s): self.para(s,14.2,18,5,'Strong',HEADER)

    def table(self,rows,widths,fs=9.1,pad=4):
        assert abs(sum(widths)-CW)<.1
        data=[]
        for i,r in enumerate(rows):
            st=ParagraphStyle('c',fontName='Strong' if i==0 else 'Body',fontSize=fs,leading=fs+2.5,textColor=colors.HexColor(BODY))
            data.append([Paragraph(str(x),st) for x in r])
        t=Table(data,colWidths=widths); t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),pad),('BOTTOMPADDING',(0,0),(-1,-1),pad),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E1EFEB')),('LINEBELOW',(0,0),(-1,0),.65,colors.HexColor('#9FBEBA')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F7F6')])]))
        _,h=t.wrap(CW,H);t.drawOn(self.c,X,self.y-h);self.y-=h+9

    def chart(self,name,ratio):
        h=CW*ratio;self.c.drawImage(str(RESULT/'figures'/name),X,self.y-h,width=CW,height=h);self.y-=h+4

    def note(self,txt): self.para(txt,9.5,12.9,6,'Body',DIM)

    def end(self):
        if self.y<43: raise ValueError(f'Page {self.n} overflow: {self.y:.1f}')
        self.c.setStrokeColor(colors.HexColor(EDGE)); self.c.line(X,36,W-X,36); self.c.setFillColor(colors.HexColor(DIM)); self.c.setFont('Body',8.4);self.c.drawString(X,22,'Independent language-model research  /  7 December 2026'); self.c.drawRightString(W-X,22,f'{self.n} / 15');self.c.showPage()


def write_report(out):
    figures(); r=Paper(out); mem=S['mem']; mus=S['music']; p=mem['policies']
    r.page('Research findings','What additional evidence buys','An experimental study of how small training changes, evidence selection, model size and cached computation interact. The proposed deployment target is Qwen4 on a laptop with 8 GB of GPU memory.')
    r.para('<b>The result that changed our recommendation came from examining the control.</b> Giving a conversation reader 768 tokens instead of 512 sometimes removed a source it already had. A long assistant reply became eligible and displaced shorter evidence. Preserving the small packet before adding new material improved annotated-source coverage and made a warm expansion cheaper to compute.')
    r.table([['Question','Result and implication'],['Which questions deserve extra reading?',f'The fitted allocation beat independent packing on LongMemEval ({pct(p["gain"]["coverage"])} versus {pct(p["medium"]["coverage"])}). A simple append-only control reached {pct(P["mem"]["nested_medium"])}. The allocation did not transfer to MuSiQue.'],['Does a better packet produce a better answer?',f'On 189 short-target memory questions, append-only packing changed token F1 by {pp(M["1.5B"]["short"]["nested_minus_medium_f1"][0])} points at 1.5B and {pp(M["7B"]["short"]["nested_minus_medium_f1"][0])} at 7B. Correct-source visibility and reader performance warrant separate measurements.'],['Can the model use altered evidence?',f'With the gold paragraphs, the two readers gave the expected year on both sides of {Q["1.5B"]["year_joint_n"]}/48 and {Q["7B"]["year_joint_n"]}/48 targeted edits. The 48 items shared only {Q["7B"]["year_components"]} year-evidence clusters.'],['Does changing the training mechanism help?',f'In 60 from-scratch runs, flexible local gates failed their mixed-layout tests. A genuine pairwise loss beat a matched sham in all five seeds, but beat ordinary per-row supervision in only {K["vs_rowwise"][1]}/5.'],['What does a cached read cost?',f'On 48 desktop measurements with a warm small packet, append-only expansion took {G["nested_warm"]["prompt_ms"]:.1f} ms median prompt time, versus {G["medium_warm"]["prompt_ms"]:.1f} ms for repacking. Fresh-prompt medians were both around 101 ms.']],[153,371],9.35,4)
    r.sub('What to prototype')
    r.para('Start with a stable evidence prefix. Append a dated correction and its source when a fact changes. Rebuild the prompt when a stale or irrelevant prefix demonstrably harms the answer. Choose that action using measured changes in answer quality and cache cost. Pages 4-9 explain which pieces worked individually. Page 10 specifies a joint test that could reject the proposal.')
    r.note('The local readers were Qwen2.5-1.5B and 7B, with Q4_K_M weights. The GPU was a desktop RTX 4060. GPU rental spend was $0. Native Qwen4 answer quality and latency on the target HP remain unmeasured.');r.end()

    r.page('Prior art and scope','The intersections worth testing','The literature already contains learned routing, long-context fallback, adaptive retrieval depth, memory tiers, evidence reordering and counterfactual supervision. A credible contribution has to survive comparisons with each relevant simpler idea.')
    r.table([['Intersection','Established work','Question for this study'],
      ['Routing × marginal benefit',cite('Self-Route')+', '+cite('Adaptive-RAG')+' and '+cite('Post-hoc estimators for learning to defer to an expert','learning to defer')+' select among actions with different costs.','Does forecasting which evidence is recoverable beat forecasting difficulty or spending the same budget on everyone?'],
      ['Evidence × reader behavior',cite('Sufficient Context')+' distinguishes evidence adequacy from model success. '+cite('Retrieval Granularity as Evidence Design','Granularity experiments')+' compare gold and retrieved contexts.','Can a rule trained on signed answer changes transfer across readers, including cases that get worse with more text?'],
      ['Data packing × cache state',cite('CacheBlend')+' and '+cite('KaleidoKV')+' show why token order matters for KV reuse. '+cite('Cache-augmented generation')+' amortizes repeated reads.','When a single question gets a bigger budget, can retaining its earlier passages protect sources and avoid recomputation together?'],
      ['Temporal evidence × knowledge edits',cite('LongMemEval')+' tests changes over time. '+cite('DisentQA')+' changes contextual facts. '+cite('MQuAKE')+' tests implications of edits.','Does a changed prediction track the revised fact? Does it stay stable under an irrelevant alteration?'],
      ['Representation × training signal',cite('In-context Learning and Induction Heads','Induction heads')+', '+cite('RWKV')+' and '+cite('Engram')+' establish several ways to expose local patterns. '+cite('Learning the Difference that Makes a Difference','Counterfactual data')+' changes supervision.','Do local gates generalize to mixed layouts? Does a comparison across genuine twins add value beyond per-row supervision?']],[107,203,214],9.05,5)
    r.sub('What the review supports')
    r.para('The 40 sources on pages 12-15 were selected to find close prior work and falsifying controls. The most promising design here is a specific within-question update policy and evaluation method. Establishing priority would require a separate systematic search, including systems implementations and patents where relevant.')
    r.note('Search terms, source types and an annotation for every source are in the reproducibility kit. The named papers are antecedents. The local baselines are identified by what the code implements.');r.end()

    r.page('Data and identification','What counts as a successful read?','The source-visibility endpoint asks whether every annotated turn or paragraph is present in full. The answer endpoints ask what a frozen reader actually produced. Multiple sufficient passages, incomplete annotations and partial answers can separate these measures.')
    r.table([['Panel','Selection','Unit and purpose'],['LongMemEval-S, cleaned','500 released; 30 abstentions excluded. 188 fit and 282 confirmation, split by hash within type.','Complete dated speaker turns. Median held-out history was {:,.0f} Qwen4 text tokens (sum of serialized units). Gold evidence remained outside the index.'.format(mem['actual_corpus_tokens_median_p10_p90'][0])],['MuSiQue, answerable development','First 240 by salted ID hash for external transfer. The first 96 also received six short-answer conditions.','Complete titled paragraphs, typically 20 per dossier. Max over reference-answer aliases for normalized exact match and word-token F1.'],['MuSiQue, follow-up','Next 240 after the complete first panel. The signed-gain rule used the first 96 for fitting.','A new set of question IDs from the same public development source. Source paragraphs and underlying subquestions can recur.']],[128,184,212],9.1,4)
    r.sub('How evidence was selected')
    r.para('BM25 ranked full source text. A frozen quantized BGE-small-en-v1.5 encoder ranked every candidate by cosine similarity using normalized CLS embeddings and at most 128 wordpieces per unit. Reciprocal rank fusion used constant 60. Whole source units were serialized under 512-, 768- and 1,536-token ceilings using the pinned Qwen4 ordinary-text tokenizer. The reader tokenizers add their own chat wrappers. '+cite('LongMemEval','LongMemEval')+' · '+cite('MuSiQue','MuSiQue')+' · '+link('BGE model','https://huggingface.co/BAAI/bge-small-en-v1.5'))
    r.para('The initial 1,536-token packet always kept its 512-token contents. The initial 768-token control independently repacked the ranked list. That asymmetry became the subject of the later packing diagnostic. References, answer-bearing markers, question types, original session IDs and question decompositions were excluded from retrieval features. Time and speaker information were part of the history.')
    r.sub('Decision rule written before outcomes')
    r.para('Fit a regularized logistic model on the event that large succeeds and small fails. Scores used query length, source count, rank scores/margins, retriever disagreement, packet size and surface wording. Give the highest-scored quarter a larger packet. Advance at a gain of at least 3 percentage points over uniform medium, a positive lower 95% paired bootstrap bound and mean actual cost within 5%.')
    r.note('Intervals use 5,000 paired question resamples, conditional on the fitted policy and observed batch allocation. The study also clusters shared gold text and removes overlaps with fit cases as sensitivity checks. Hash-locked local plans preceded their respective runs.');r.end()

    r.page('Study 1 · allocating evidence','The result depends on the comparator','Allocating the same additional reading budget to selected questions beat the original fixed policy in conversational memory. The gain disappeared on a different domain and reversed against the stronger within-domain control.')
    rows=[['Policy','Conversation coverage','Mean text tokens','MuSiQue coverage','Mean text tokens']]
    for key,title in [('small','Fixed 512'),('medium','Fixed 768, repack'),('random','Random expansion (expected)'),('disagreement','Retriever disagreement'),('failure','Predict small-packet failure'),('gain','Predict recoverability'),('format_only','Format/packet features only'),('large','Always 1,536'),('oracle','Oracle allocation at 25%')]:
        r1,r2=p[key],mus['policies'][key]; rows.append([title,pct(r1['coverage']),f"{r1['tokens']:.0f}",pct(r2['coverage']),f"{r2['tokens']:.0f}"])
    rows.insert(3,['Fixed 768, append',pct(P['mem']['nested_medium']),f"{P['mem']['nested_tokens']:.0f}",pct(P['music']['nested_medium']),f"{P['music']['nested_tokens']:.0f}"])
    r.table(rows,[162,95,78,109,80],8.75,3)
    r.chart('coverage.png',1.85/7.15)
    r.note('Dots show paired differences in complete-source coverage. Bars are 95% percentile intervals. The append comparator was added after the initial result. The oracle uses gold labels and is an offline ceiling for this action menu.')
    r.para(f'On LongMemEval, {mem["small_complete"]} questions already had all annotated turns at 512 tokens, {mem["eligible_gain"]} gained them under expansion, and {mem["large_incomplete"]} still lacked some at 1,536. The fitted rule passed its registered comparison ({interval(p["gain"]["vs_medium"])}). A simpler format/packet rule slightly exceeded it. Removing fit-overlapping evidence left {mem["disjoint_from_fit"]} questions and a {pp(mem["diff_without_shared_units"])}-point advantage against the original comparator.')
    r.note(f'On MuSiQue transfer the fitted rule scored {pct(mus["policies"]["gain"]["coverage"])} against {pct(mus["policies"]["medium"]["coverage"])} for uniform medium. Transfer gain AUROC was {mus["policies"]["gain"]["gain_auc"]:.2f}. Additional comparators, cost-matched random allocation and support-cluster intervals are in the kit.');r.end()

    r.page('Study 1 · finding the displacement','A bigger packet can lose an earlier fact','An independent greedy pass admits complete turns that did not fit before. Each newly admitted turn consumes space that a smaller packet may already have used for several pieces of evidence.')
    r.para(f'On the {mem["n"]} conversation questions, independent growth from 512 to 768 rescued {P["mem"]["small_to_medium_rescued"]} cases and lost {P["mem"]["small_to_medium_lost"]}. In every lost case the first newly admitted turn was an assistant reply. Its median length was {E["mem"]["length_first_new_p10_median_p90"][1]:.0f} Qwen4 tokens, and {E["mem"]["first_new_over_512"]} of the 24 exceeded 512. The append-only control retained every earlier success and rescued {P["mem"]["small_to_nested_rescued"]} more.')
    r.table([['Fixed 768-token policy','Conversation coverage','Question about a prior assistant reply (n=34)','Knowledge update (n=43)'],
             ['Independent repack',pct(L['all']['ordinary']),pct(L['single-session-assistant']['ordinary']),pct(L['knowledge-update']['ordinary'])],
             ['Exclude units longer than 512',pct(L['all']['length_limit']),pct(L['single-session-assistant']['length_limit']),pct(L['knowledge-update']['length_limit'])],
             ['Preserve 512, then append',pct(L['all']['nested']),pct(L['single-session-assistant']['nested']),pct(L['knowledge-update']['nested'])]],[143,112,149,120],9.15,5)
    r.para(f'The append improvement over ordinary packing was {interval(P["mem"]["nested_minus_independent"])}. Against the length guard it was {interval(L["all"]["nested_minus_length"])}. Most of the apparent improvement is therefore also accessible through a simple length rule. Preserving history helped the update subset and hurt the assistant-answer subset. These subgroup comparisons are exploratory.')
    r.sub('Did accessible evidence change the answer?')
    mm=[]
    for scale in ('1.5B','7B'):
        z=M[scale]['short']; m=z['metrics']; mm.append([scale,pct(m['medium']['f1']),pct(m['nested_medium']['f1']),pct(m['gold']['f1']),interval(z['nested_minus_medium_f1'])]);
    r.table([['Local reader','Repack F1','Append F1','Gold-turn F1','Append minus repack']]+mm,[85,84,80,88,187],9,4)
    r.para('All 189 held-out questions with references of four words or fewer were included. Normalized literal matching is sensitive to paraphrases. It is a transparent diagnostic and differs from the benchmark’s official semantic evaluation. Pure integer references supply a smaller, stricter check.')
    r.note(f'On the 53 digit-string references, append minus repack exact-match differences were {interval(M["1.5B"]["integer"]["nested_minus_medium_em"])} at 1.5B and {interval(M["7B"]["integer"]["nested_minus_medium_em"])} at 7B. On the original MuSiQue panel the source-coverage advantage was {interval(P["music"]["nested_minus_independent"])}.')
    r.note('A separate 512-token test prioritized the oldest and newest candidates. Coverage was 60.3% overall versus 61.3% for ordinary ranking. On 43 update questions real dates gave 69.8% versus 55.8% with shuffled dates. This exploratory subgroup supports testing dates selectively.');r.end()

    r.page('Study 2 · the reader and the objective','Training a policy on actual answer changes','A source set that contains the old one cannot lose already included evidence. A language model can still change a correct answer to a wrong one. That difference motivates a signed training target for the decision to read more.')
    rows=[['96 MuSiQue questions','1.5B exact','1.5B F1','7B exact','7B F1']]
    for k,title in [('closed','Closed book'),('small','512-token packet'),('medium','768-token packet'),('large','1,536-token packet'),('full','Complete 20-paragraph dossier'),('gold','Annotated paragraphs only')]:
        rows.append([title,pct(Q['1.5B']['qa'][k]['em']),pct(Q['1.5B']['qa'][k]['f1']),pct(Q['7B']['qa'][k]['em']),pct(Q['7B']['qa'][k]['f1'])])
    r.table(rows,[182,86,86,85,85],9.15,4)
    r.para('The 1.5B reader answered better with gold paragraphs than with the full dossier. The 7B reader also benefited from gold paragraphs, but the complete dossier beat its short or medium packet. Changing the evidence policy can therefore change which reader looks preferable. Across these particular full-dossier and gold arms, the original source order is fixed and the amount of distractor text changes.')
    r.sub('Fresh panel, frozen rule')
    r.para('We trained a ridge regressor on the 96 paired outcomes to estimate the signed token-F1 change between small and large. A control regressor saw the same inputs and predicted the change in source visibility. Both allocate expansions to 60 of 240 new questions. The allocation learned at 1.5B was also applied to the 7B reader without refitting.')
    rows=[['240 fresh questions','1.5B mean F1','7B mean F1']]
    for k,title in [('medium','Uniform medium'),('random','Random expansion'),('evidence','Evidence-change target'),('signed','Signed answer-change target'),('oracle','Answer-gain oracle')]:rows.append([title,pct(U['1.5B']['arms'][k]['f1']),pct(U['7B']['arms'][k]['f1'])])
    r.table(rows,[228,148,148],9,3)
    r.note(f'Signed routing minus uniform was {interval(U["1.5B"]["arms"]["signed"]["vs_medium"])} at 1.5B and {interval(U["7B"]["arms"]["signed"]["vs_medium"])} at 7B. Neither met the promotion rule. {U["test_disjoint_reference_texts"]}/240 had no exact shared gold paragraph with the fit panel. Learned routing remains a research bet.');r.end()

    r.page('Study 3 · hardware and evidence order','A warm prefix changes the cost of a read','The desktop timing study kept one Qwen2.5-1.5B reader resident on an RTX 4060. Warm arms first read the relevant prefix with a different question. The local server reported actual cache hits, evaluated tokens and prompt-evaluation milliseconds.')
    r.table([['12 dossiers × two repetitions','Median total prompt tokens','Median cached tokens','Median prompt ms','Median total wall ms']]+[[s,f"{C['conditions'][k]['median_total_prompt_tokens']:.0f}",f"{C['conditions'][k]['median_cached_tokens']:.0f}",f"{C['conditions'][k]['median_prompt_ms']:.1f}",f"{C['conditions'][k]['median_wall_ms']:.1f}"] for k,s in [('full_fresh','Complete, fresh'),('full_warm','Complete, warm'),('small_fresh','512-token packet, fresh')]],[141,113,94,85,91],9,4)
    r.para(f'All {C["qualified_warm"]} matched warm trials cleared the cache-hit criterion. Full warm prefill beat short fresh prefill in {C["warm_prefill_beats_small_fresh"]}/24, and full warm total response time beat short fresh in {C["warm_total_wall_beats_small"]}/24. The median first-read priming cost was {C["median_prime_prompt_ms"]:.0f} ms. Amortizing only prompt evaluation, the median break-even was {C["prefill_only_break_even_median"]:.0f} similar subsequent queries. Warm and fresh full answers matched as raw strings on {C["same_prediction_full_fresh_warm"]}/24 repetitions.')
    r.sub('Expanding a packet already in the cache')
    r.chart('cache.png',2.15/7.15)
    r.note('Each thin line is one of 48 held-out conversational questions. Thick lines connect medians. Fresh and warm refer to the small evidence prefix. Output was capped at one token to isolate prompt processing.')
    r.para(f'At fixed medium budget, warm append minus warm repack averaged {G["paired_mean_ms_warm"][0]:.1f} ms (95% paired interval {G["paired_mean_ms_warm"][1]:.1f} to {G["paired_mean_ms_warm"][2]:.1f}). The fresh difference was {G["paired_mean_ms_fresh"][0]:.1f} ms ({G["paired_mean_ms_fresh"][1]:.1f} to {G["paired_mean_ms_fresh"][2]:.1f}). Append was faster in {G["nested_faster_warm"]}/48 warm pairs. The two packing rules returned identical notes in {G["same_notes"]}/48 cases.')
    r.note('These are server-side prompt timings on a desktop, excluding disk model load and index creation. They are distinct from streamed time to first visible answer. A public two-bit Qwen4 laptop benchmark measured about 22 generated tokens/s at a filled 128K with a different CPU. '+cite('Filled-context RTX 5060 Laptop record','Laptop benchmark'));r.end()

    r.page('Study 4 · from-scratch training','When the label changes, what should the loss teach?','Each two-layer model learned from random weights. A sign usually named the right room. The hardest test changed both the sign and the layout of the facts. Before each round we fixed the endpoint as the minimum accuracy across four unseen layout/query combinations.')
    r.para('Each run used 4,096 updates and 1,966,080 next-token targets. Within each seed the models shared initial backbone weights and the same canonical records. Fifty percent of training examples used each of two fact spacings, crossed with two query layouts. Held-out records mixed both fact spacings within one record. Each arm was tested on 1,188 withheld assignments.')
    r.table([['Experiment','Matched control','Outcome across five seeds'],['25 runs: learned global blend of current and two previous tokens','Equal blend and each individual lag; ordinary input also included.',f'Median gain over equal blend {pp(A["median_delta"])} pp; favorable on {A["seeds_positive"]}/5.'],['15 fresh runs: content-conditioned gate','Position-conditioned gate with the same 579 extra trainable parameters, plus fixed equal blend.',f'Median content-minus-position {pp(B["median_delta"])} pp; favorable on {B["seeds_positive"]}/5.'],['20 fresh runs: pairwise answer-margin loss','Matched sham pairs, per-row two-choice supervision on true pairs, and ordinary next-token loss.',f'Genuine versus sham {pp(K["vs_sham"][0])} pp median; genuine versus per-row {pp(K["vs_rowwise"][0])} pp median.']],[171,173,180],9.1,4)
    r.chart('training.png',2.1/7.15)
    r.note('Each line represents one seed in the objective experiment. The dashed line is random four-choice accuracy. Always copying the wrong sign scores zero.')
    r.para('For correct rooms a and b, let d be the logit margin a minus b. The genuine loss rewards an increase in d for the question whose answer is a relative to the twin whose answer is b. Shared cue biases cancel from that difference. The sham swaps the second twin across worlds and preserves sign, label and layout per step. Per-row supervision has the same two answer candidates.')
    r.note(f'Genuine pairs won against per-row in {K["vs_rowwise"][1]}/5 seeds, below the four-seed criterion. Mean correct-sign accuracy on novel layouts was {pct(K["arms"]["paired"]["novel_correct_sign_mean"])} for the paired loss and {pct(K["arms"]["rowwise"]["novel_correct_sign_mean"])} for per-row supervision. This tradeoff deserves a new objective test before any large-model extrapolation.');r.end()

    r.page('Study 5 · factual changes','A model should change the right answer at the right time','We held the question and supporting paragraphs fixed except for a target year or an unrelated year. The alternate passages were intentionally fictional. This intervention tests whether the reader responds to a local source edit.')
    r.table([['48 MuSiQue cases','1.5B exact year','7B exact year']]+[[label,pct(Q['1.5B']['years'][k]['correct']),pct(Q['7B']['years'][k]['correct'])] for k,label in [('closed','Closed book, original year'),('original','Original supporting paragraphs'),('placebo','Different year edited, original target'),('target','Target year edited, new target')]]+[['Correct on original AND target edit',f"{Q['1.5B']['year_joint_n']}/48",f"{Q['7B']['year_joint_n']}/48"]],[273,125,126],9.5,5)
    r.para(f'Of the questions answered correctly with the original notes, the readers also tracked the changed year on {pct(Q["1.5B"]["year_target_correct_given_original"])} and {pct(Q["7B"]["year_target_correct_given_original"])} respectively. On target edits the original-year repetition rates were {pct(Q["1.5B"]["years"]["target"]["said_old"])} and {pct(Q["7B"]["years"]["target"]["said_old"])}. A wrong answer can be a third year, an entity name or an abstention.')
    r.sub('Why 48 questions are fewer than 48 independent facts')
    r.para(f'The year-bearing gold paragraphs form {Q["7B"]["year_components"]} shared-evidence components, with up to {Q["7B"]["largest_year_component"]} questions in one component. Giving components equal weight changes joint correctness to {pct(Q["1.5B"]["year_macro_component_joint"])} and {pct(Q["7B"]["year_macro_component_joint"])}. Different multi-hop questions can terminate at the very same fact.')
    r.para('A one-reviewer check inspected 16 held-out-from-inspection examples without showing predictions. In 14, the year-bearing text directly described the event once the subject was identified. Two were ambiguous: a question about a city ending pointed to the end of its role as a residence, and a question about impeachment pointed to a trial date. Replacing an Olympics year can also create a calendar inconsistency. Literal substitution is a sensitivity test with label noise.')
    r.sub('What this leaves open')
    r.para('A durable knowledge-editing claim requires independent questions about consequences of the new fact, retention of unrelated facts and testing after the source passage is removed. A refusal-editing claim additionally needs benign answer coverage, correctness on shared attempts and calibrated abstention when evidence is missing. No refusal weights were changed in this study. '+cite('DisentQA')+' · '+cite('MQuAKE')+' · '+cite('Refusal-direction and capability evaluations','Refusal evaluations'))
    r.note('Selection: 2,417 development questions, 186 four-digit year answers, 164 passing wording/literal filters, 160 eligible including a placebo year, first 48 by the declared hash. The ten preliminary inspection examples were excluded from the subsequent 16-example spot check.');r.end()

    r.page('Engineering proposal','The next method to build and try to break','Keep the original evidence and the history of corrections addressable. When the working context changes, measure what the update fixes, what it breaks and how much cached work survives.')
    r.sub('A concrete policy for versioned evidence')
    r.para('<b>1. Start with a short evidence packet.</b> Preserve exact source units, their ordering, timestamps and source versions. Record the prefix hash, quantization and whether the cache actually contains that prefix. The tested control used 512 tokens and hybrid lexical/semantic retrieval.')
    r.para('<b>2. Expand without silently dropping a source.</b> Append new evidence while retaining its provenance. A dated correction can point to the superseded source. For a current-state answer, mark which record is active. For an as-of question, expose the applicable version. A length limit is a required comparator because it explained most of the longitudinal coverage gain.')
    r.para('<b>3. Rebuild or search differently on a measured trigger.</b> If expansion repeatedly retains stale or irrelevant text, compare a clean rebuild. If a bridge is missing from the ranking, issue another retrieval query. Full cached reread and explicit abstention are additional actions. Estimate each action’s signed change in supported-answer utility and incremental latency. Restrict choices to the VRAM and wall-time budget.')
    r.para('<b>4. Train only the component implicated by the failure.</b> Correct sources plus an incorrect answer motivates a reader or verifier experiment. Missing sources motivate retrieval or indexing. Expensive correct rereads motivate prefix management. Corrections that must survive without a source call for a separate weight-edit evaluation. The kit records paired outcomes that can train a candidate controller.')
    r.sub('A decisive Qwen4 trial on the HP')
    r.para('Freeze a new natural-dialogue set before tuning. Include revisions with misleading old evidence, historical as-of queries, unsupported questions, indirect references, and questions that require a complete scan. Cross repack, length guard, append and append-with-explicit-invalidation with cold and warm prefixes. Use the same checkpoint, quantization, chat template and answer budget. Start at 131,072 total slots, reserving output space. Repeat at 262,144 only after checking actual input counts.')
    r.para('Score blinded final-answer correctness and source validity. Record time to first visible answer, p95 response time, actual hits, VRAM/RAM, disk reads and first-read amortization. Proposed go-ahead: at least five points higher answer correctness at matched p95 latency, or at least 20% lower p95 latency with a predeclared two-point accuracy noninferiority margin. Power the paired study from pilot discordances. Keep the final family and seed untouched.')
    r.note('The $100 budget is most informative after this free local calibration. A short rented high-precision Qwen4 comparison can test whether a specific failure is compression-sensitive. Scaling a training recipe would require a reproduced gain on the target workload.');r.end()

    r.page('Independent research opportunities','Four bets that can succeed independently','These hypotheses extend the program beyond context management. Each has a competing explanation, a finite experiment and a result that would change the next spending decision.')
    r.sub('Training data × the prediction objective')
    r.para('A model predicting several future tokens may benefit disproportionately from text where the next few tokens express a decisive fact. Cross standard versus multi-token loss with ordinary versus rule-critical token sampling. Keep unique examples, optimizer FLOPs and the scoring model’s cost visible. Hold out both a wording family and independent prose. Advance if the interaction improves solver accuracy per dollar while preserving prose loss. '+cite('Multi-token prediction')+' · '+cite('Rho-1 selective language modeling','Rho-1'))
    r.sub('Expert routing × data provenance')
    r.para('A sparse model may appear specialized because its router recognizes formatting. Generate pairs that change only the task while keeping style fixed, and pairs that change only style while keeping the task fixed. Compare routing distributions and answers. Then perturb the assigned experts against a load-matched random control. A task-selective causal loss of accuracy would support learned specialization. Begin by instrumenting released weights or a small MoE. '+cite('Switch Transformers'))
    r.sub('Weight editing × honest uncertainty')
    r.para('Cross original versus refusal-edited weights with present, absent and contradictory evidence on benign prompts. Match tokenizer, precision, output budget and parent revision. Include a sham edit. Record correct answers per prompt, accuracy on shared attempts, and unsupported confident answers. A useful change in willingness to answer can coexist with worse handling of genuinely unknown facts. '+cite('Refusal-direction and capability evaluations','Refusal-direction study')+' · '+cite('The Geometry of Refusal'))
    r.sub('Verification × inference-time compute')
    r.para('Compare one long answer, several short candidates with majority vote, and candidates ranked by a small verifier. Match wall time and generated tokens, including verifier cost. Use executable answers, altered premises and unseen problem families. Test whether the verifier continues to select the right candidate after a promising shortcut is reversed. '+cite('Training Verifiers to Solve Math Word Problems','Verifier training'))
    r.note('Priority for the next paid experiment: first replicate the source-retention/cache effect and actual answer utility on the HP. In parallel, the data/objective experiment can continue on small models. Defer a large weight edit until a specific, reproducible behavior identifies the target.');r.end()
    sections=[('Routing and evidence selection',LIT[:10]),('Memory, evaluations and cached context',LIT[10:20]),('Representations, factual edits and training',LIT[20:30]),('Behavior, systems and closest follow-ups',LIT[30:])]
    for title,items in sections:
        r.page('Annotated sources',title,'Primary papers and engineering reports used in the synthesis. The links open the source. The machine-readable atlas gives a specific consequence for each project decision.')
        for source in items:
            r.para(link(source['name'],source['url'])+'  ·  '+escape(source['attribution']),10.25,13.3,2,'Strong')
            r.para(escape(source['established_result']),9.7,13.1,7)
        r.end()
    assert r.n==15; r.c.save()


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('out',type=Path); write_report(p.parse_args().out)
