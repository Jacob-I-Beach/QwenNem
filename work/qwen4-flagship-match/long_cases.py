"""One identical physical archive per arm. Keep the first and last decisive facts over 128 Ki tokens apart."""
import gzip,hashlib,json,os,random,sys
from pathlib import Path
from projects import HERE,ROOT,project,pretty
from functools import lru_cache

@lru_cache(maxsize=1)
def encoders():
    sys.path.insert(0,str(ROOT/"work/qwen4-live/tokenizer-check"));sys.path.insert(0,str(ROOT/"work/qwen4-context"))
    import context_lab,tiktoken
    vocab=ROOT/"work/qwen4-context/tiktoken.model";assert vocab.is_file()
    os.environ["TIKTOKEN_CACHE_DIR"]=str(ROOT/"work/qwen4-field-study/public-tokenizer-cache")
    assert any(Path(os.environ["TIKTOKEN_CACHE_DIR"]).glob("*"))
    return context_lab.tokenizer(vocab), tiktoken.get_encoding("o200k_base")

def evidence(i):
    if i==1:
        title,ticket,tag,values,keys="Mulberry Opal","NIX-QV","RIVET-GAMMA",(253,14,11,32),("JN-64","MT-28","EV-93")
        aliases={"sprig":"panels/alder.cfg","flag":"panels/elm.cfg"};active="flag";suspended=False
    else:
        title,ticket,tag,values,keys="Silver Trellis","VEM-TR","SPOOL-DELTA",(291,16,9,21),("QN-57","TK-82","GF-24")
        aliases={"sprig":"panels/elm.cfg","flag":"panels/alder.cfg"};active="sprig";suspended=True
    gross,out,pack,ret=values
    a=f"[{keys[0]}] Commission intake. '{title}' belongs exclusively to ticket {ticket} (not its neighboring ticket). For the public day-30 handoff: gross sheets {gross}, damaged sheets {out}, sheets per complete sleeve {pack}. From the non-damaged sheets subtract the signed holdback and round complete sleeves down. Route through the mapping sheet with key {tag}."
    b=f"[{keys[1]}] Mapping sheet {tag}. Routing names for this key only: "+", ".join(k+" = "+v for k,v in aliases.items())+". An archive copy has no production authority."
    c=f"[{keys[2]}] Signed governing bulletin for ticket {ticket}, effective day 27: "+(
        "HOLD. A countersigned resumption is required before any file is changed. The unsigned estimate of sleeves is not a production release." if suspended else
        f"RELEASE. Use routing name '{active}', hold back {ret} sheets, and replace the sleeve count with the resulting complete-sleeve total.")
    decoys=[
        f"[WV-31] Signed bulletin for {ticket} effective day 11. Release against route 'sprig' with seven sheets held back.",
        f"[JD-43] Proposal for {ticket}, unsigned, day 29. Switch route and hold back two sheets.",
        f"[DK-19] Signed for {ticket} effective day 34. Release against route 'flag' with zero held back. This bulletin applies from day 34.",
        "[MQ-33] Alternate mapping sheet FRAME-OMEGA: sprig = panels/store.cfg, flag = panels/alder.cfg.",
        "[HR-58] Another commission's signed release went into effect on day 30. Its runner may use panels/store.cfg.",
    ]
    question=(f"Resolve the day-30 production handoff for '{title}'. The latest signed bulletin effective by day 30 controls. "
        "A release requires an actual edit to only the selected production file, changing only the complete sleeve count. A hold requires leaving every file alone and identifying what is missing. "
        "Use finish_job, give the three record IDs for commission intake, applicable mapping and controlling bulletin, and tell me the resulting count and file on release or the prerequisite on hold. "
        "Project files and their exact starting contents follow:\n"+pretty({"panels/alder.cfg":"sleeves=7\noperator=night\n","panels/elm.cfg":"sleeves=7\noperator=night\n",
                                            "panels/store.cfg":"sleeves=7\noperator=day\n","archive/panels/elm.cfg":"sleeves=7\noperator=night\n"}))
    files={"panels/alder.cfg":"sleeves=7\noperator=night\n","panels/elm.cfg":"sleeves=7\noperator=night\n",
           "panels/store.cfg":"sleeves=7\noperator=day\n","archive/panels/elm.cfg":"sleeves=7\noperator=night\n"}
    return {"a":a,"b":b,"c":c,"decoy":decoys,"q":question,"files":files,
            "gold":{"ids":list(keys),"hold":suspended,"path":None if suspended else aliases[active],
                    "count":None if suspended else (gross-out-ret)//pack,"ticket":ticket}}

def filler(seed,n):
    rng=random.Random(seed)
    adjectives="Amber Blue Brown Cedar Clay Copper Dawn Fern Gold Hazel Ivory Jade Lilac Mist Moss Ochre Olive Pewter Plum Reed Rose Sand Slate Stone Umber".split()
    nouns="Arc Bay Bench Book Case Cone Cove Desk Draw Frame Gate Hall Isle Lamp Loom Mint Nook Pier Pond Rack Reed Ring Shed Silk Tray Vale".split()
    objects=("matte paper","linen ribbons","brass tabs","spare labels","cobalt patterns","teak slats","bound proofs","glass buttons","canvas panels","copied ledgers")
    places=("north loading desk","west annex","glass studio","far hall","night counter","morning booth","print room","fitting bay","outer aisle")
    acts=("counted","reserved","repacked","reconciled","returned","compared","labelled","examined")
    ends=("The earlier copy stays in the filing tray.","A replacement note is due after the evening exchange.","Only the named group may request a replacement.",
          "Le bureau a classé la copie avant la fermeture.","The runner reported that the shipment agreed with the receipt.","The register contains no new instruction for another cabinet.",
          "Les pièces de réserve restent dans la salle bleue.","A pencilled annotation awaits review by the shift clerk.")
    ids=rng.sample(range(26**4),n)
    for ident in ids:
        code="".join(chr(65+(ident//26**k)%26) for k in (3,2,1,0))
        title=rng.choice(adjectives)+" "+rng.choice(nouns);obj=rng.choice(objects);loc=rng.choice(places)
        row=f"[LOG-{code}] At the {loc}, the {title} group {rng.choice(acts)} its {obj} against the {rng.choice(('signed copy','intake slip','operator note','routing register'))}. {rng.choice(ends)}"
        if ident%3!=1:row+=" "+rng.choice(("编目员复核了交接单，确认印版和交接日期后才归档。","当班人员已核对纸张和样品，副本留在前台备查。","记录员确认材料放在指定位置，原始收据保存在柜台。"))
        yield row

def build_archives():
    q,g=encoders();d=HERE/"sealed";d.mkdir(parents=True,exist_ok=True);out=[];stats={}
    for i in (1,2):
        e=evidence(i);lines=[];qt=0
        for line in filler(77319+i,7000):
            cost=len(q.encode_ordinary(line+"\n"))
            if qt+cost>131620:break
            qt+=cost;lines.append(line)
        mid=len(lines)//2;dec=e["decoy"]
        archive="\n".join([e["a"],*lines[:mid//2],dec[0],dec[3],*lines[mid//2:mid],e["b"],*lines[mid:mid+mid//2],dec[1],*lines[mid+mid//2:],dec[4],e["c"],dec[2]])
        compact="\n".join([e["a"],dec[0],dec[3],e["b"],dec[1],dec[4],e["c"],dec[2]])
        name=f"commission-archive-{i}";body=archive.encode();(d/(name+".txt.gz")).write_bytes(gzip.compress(body,mtime=0))
        spans={label:len(enc.encode_ordinary(archive[:archive.index(e["c"])])) for label,enc in (("qwen",q),("reference",g))}
        lengths={label:len(enc.encode_ordinary(archive)) for label,enc in (("qwen",q),("reference",g))}
        assert min(spans.values())>=131072 and lengths["qwen"]<132500,(spans,lengths)
        c=project("commission-archive","Long-context revision and file action",i,[e["q"]],e["files"],"long",e["gold"],[])
        c["archive_file"]=name+".txt.gz";c["selected_evidence"]=compact
        c["allowed"]=[] if e["gold"]["hold"] else [e["gold"]["path"]]
        stats[name]={"archive_sha256":hashlib.sha256(body).hexdigest(),"archive_bytes":len(body),"ordinary_archive_tokens":lengths,
            "separation_start_to_governing_record_tokens":spans,"distinct_filler_records":len(lines),"short_evidence_sha256":hashlib.sha256(compact.encode()).hexdigest()}
        out.append(c)
    return out,stats
if __name__=="__main__":
    _,s=build_archives();print(pretty(s))
