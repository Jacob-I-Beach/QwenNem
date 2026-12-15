"""Plot verified completion and throughput with the two project sets kept distinct."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,MaxNLocator
import study as st

def make(primary,replication):
    order=["direct","think","focus","check","cheap","model","learned","taught","delivered_fit"]
    names=["All files, direct","All files, high thinking","Retrieved evidence","Precheck + retrieved evidence","CPU rule selects","Qwen selects","Learned CPU policy","Learned policy + lesson","Learned from delivered work"]
    extra=st.get(st.OUT/"delivered-reward-results.json")
    replication={**replication,"metrics":{**replication["metrics"],"delivered_fit":{"completed":extra["rendered_complete"],"n":extra["n"],"jobs_per_min":extra["jobs_per_min"]}}}
    fig,axes=plt.subplots(1,2,figsize=(11,6.1),sharey=True,layout="constrained")
    colors=("#315b80","#19816e")
    maxrate=max(v["jobs_per_min"] for s in (primary,replication) for v in s["metrics"].values())
    for ax in axes:
        ax.set_axisbelow(True);ax.grid(axis="x",color="#d9dfdf",linewidth=.6)
        ax.spines[["top","right","left"]].set_visible(False);ax.tick_params(axis="y",length=0)
    for idx,(card,label) in enumerate(((primary,"Primary · 32 jobs"),(replication,"Replication · 16 jobs"))):
        for j,arm in enumerate(order):
            val=card["metrics"].get(arm)
            if val is None:continue
            y=j+(-.16 if idx==0 else .16)
            fraction=val["completed"]/val["n"];rate=val["jobs_per_min"]
            axes[0].barh(y,fraction,height=.27,color=colors[idx],label=label if j==0 else None)
            axes[1].barh(y,rate,height=.27,color=colors[idx])
            axes[0].text(fraction+.012,y,f"{val['completed']}/{val['n']}",va="center",fontsize=8)
            axes[1].text(rate+.018*maxrate,y,f"{rate:.2f}",va="center",fontsize=8)
    axes[0].set_yticks(range(len(names)),names);axes[0].invert_yaxis()
    axes[0].set_xlim(0,1.21);axes[0].set_xticks([0,.25,.5,.75,1]);axes[0].xaxis.set_major_formatter(PercentFormatter(1))
    axes[1].set_xlim(0,maxrate*1.22);axes[1].xaxis.set_major_locator(MaxNLocator(5))
    axes[0].set_title("First-pass jobs completed",loc="left");axes[1].set_title("Correct jobs per minute",loc="left")
    axes[0].legend(loc="lower left",bbox_to_anchor=(0,-.18),ncol=2,frameon=False,fontsize=9)
    fig.suptitle("Completed desktop work after output formatting",fontsize=16,fontweight="bold")
    fig.savefig(st.OUT/"route-performance.png",dpi=160,facecolor="white");plt.close(fig)
