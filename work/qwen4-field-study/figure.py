"""Make a standalone skill-by-skill plot of fully completed desktop/reference jobs."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def make(metrics,out):
    keys=["qwen/neutral","qwen/all","qwen/routed","4o/neutral","4.1/neutral"]
    rows=["code and debugging","reasoning and planning","concise answer","source reconciliation","data and file delivery",
          "file operations","multi-turn steering","necessary clarification","writing for an audience","explanation and tutoring"]
    names=["Code repair","Constraint reasoning","Concise answer","Source reconciliation","Data and file delivery","File operations",
           "Changed instructions","Clarification","Writing","Tutoring"]
    values=np.array([[metrics[k]["by_skill"][sk]["complete"]/metrics[k]["by_skill"][sk]["n"] for k in keys] for sk in rows])
    fig,ax=plt.subplots(figsize=(8.2,5.7),layout="constrained")
    fig.set_facecolor("#f8f8f4");ax.set_facecolor("#f8f8f4")
    cmap=matplotlib.colors.LinearSegmentedColormap.from_list("local_teal",["#f1f2eb","#8cc2b5","#075e58"])
    ax.imshow(values,vmin=0,vmax=1,cmap=cmap,aspect="auto",interpolation="nearest")
    for y,sk in enumerate(rows):
        for x,k in enumerate(keys):
            m=metrics[k]["by_skill"][sk]
            ax.text(x,y,f"{m['complete']}/{m['n']}",ha="center",va="center",
                    color="white" if values[y,x]>.72 else "#112c30",fontsize=11)
    ax.set_xticks(range(5),["Qwen\nordinary","Qwen\nall lessons","Qwen\none lesson","GPT-4o","GPT-4.1"])
    ax.set_yticks(range(len(rows)),names);ax.tick_params(length=0,pad=8,labelsize=10);ax.xaxis.tick_top()
    ax.set_xticks(np.arange(-.5,len(keys),1),minor=True);ax.set_yticks(np.arange(-.5,len(rows),1),minor=True)
    ax.grid(which="minor",color="#fafbf6",linewidth=1.3);ax.tick_params(which="minor",bottom=False,left=False)
    for spine in ax.spines.values():spine.set_visible(False)
    ax.set_title("Completed jobs across eight unseen projects",loc="left",fontsize=17,pad=14,fontweight="bold",color="#183f43")
    fig.savefig(Path(out),dpi=160,bbox_inches="tight",facecolor=fig.get_facecolor());plt.close(fig)
