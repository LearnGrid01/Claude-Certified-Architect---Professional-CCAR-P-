import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
NAVY="#1F3864"; LIGHT="#DCE6F5"; GREY="#F2F2F2"; ACC="#C55A11"; PEACH="#FCE9D9"
def box(ax,x,y,w,h,t,fc=LIGHT,ec=NAVY,fs=8.6,bold=False,color="black"):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.08",fc=fc,ec=ec,lw=1.3))
    ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs,fontweight="bold" if bold else "normal",color=color)
def arrow(ax,x1,y1,x2,y2,color=NAVY,ls="-"):
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="-|>",color=color,lw=1.3,ls=ls))
def row(name, steps, note, hl=()):
    fig,ax=plt.subplots(figsize=(10,3.3)); ax.set_xlim(0,10); ax.set_ylim(0,3.3); ax.axis("off")
    n=len(steps); w=9.6/n-0.2
    for i,s in enumerate(steps):
        x=0.2+i*(9.6/n)
        box(ax,x,1.5,w,1.2,s,fc=NAVY if i in hl else LIGHT,color="white" if i in hl else "black",bold=i in hl,fs=8.2)
        if i<n-1: arrow(ax,x+w+0.01,2.1,x+9.6/n-0.01,2.1)
    box(ax,0.5,0.25,9.0,0.85,note,PEACH,ACC,fs=8.6)
    plt.savefig(f"shots/{name}.png",dpi=200,bbox_inches="tight"); plt.close()
row("sol1",["Cases\n(dev and\nheld-out)","Generator\n(prompt\nv1, v2, v3)","Graders:\n4 code +\n1 judge","Aggregate:\nall must pass,\nCI computed","Gate vs\nbaseline\n(exit code)"],"Release rule: the candidate must not fall more than 5 points below baseline, and multi-issue completeness must stay at or above 90%",hl=(4,))
row("sol2",["Measure\ntokens by\ncomponent","Select\nrelevant\nhistory","Cache-friendly\nlayout:\nstable first","Verify cache\nreads in\nusage fields","Cost model\nand decision\nrecord"],"Guardrail: re-run the Lab 1 evaluation after each change so that savings never trade away quality",hl=(2,))
row("sol3",["Model\nrequests a\ntool call","Validate\nname, args,\ntypes","Approval for\nwrite tools","Execute;\nscreen the\nresult","Audit log;\nlimits checked\nevery step"],"Limits stop the run: iteration cap, token budget, and a readable error returned to the model when a step is rejected",hl=(1,2))
row("sol4",["Claude Code\n(host and\nMCP client)","server.py\n(thin MCP\ndeclaration)","tools_impl.py\n(limits, views,\nerrors)","data/cases.json\n(internal notes\nnever returned)"],"Logic is separated from transport: unit tests pin behaviour without a model or an MCP library in the loop",hl=(2,))
row("sol5",["User and\nentitlements","ACL\npre-filter","BM25 +\nvector-style\nscores","Rank fusion\n(RRF), top-k","search_result\nblocks with\ncitations"],"Canary strings in restricted documents turn an invisible leak into a failing test",hl=(1,))
print("ok")
