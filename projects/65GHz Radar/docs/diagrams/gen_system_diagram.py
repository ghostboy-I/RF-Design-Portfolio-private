"""Whole-board connectivity diagram from circuit_design/system_topology.net (one PNG)."""
import collections, itertools, textwrap, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
root = pathlib.Path(__file__).resolve().parents[2]
sheet=None; nets=collections.defaultdict(set); parts=collections.defaultdict(list); title={}
for l in open(root/"circuit_design/system_topology.net"):
    if l.startswith("## SHEET"):
        k=l.split()[2]; sheet=k; title[k]=" ".join(l.split()[3:]); continue
    if l.startswith("## "): sheet=None; continue
    if sheet is None or not l.strip() or l.startswith("#"): continue
    f=[x.strip() for x in l.split("#")[0].split("|")]
    if len(f)<5: continue
    dnp=" (DNP)" if len(f)>5 and "DNP" in f[5] else ""
    parts[sheet].append(f"{f[0]} {f[1]}{dnp}")
    for t in f[4].split():
        if "=" in t:
            n=t.split("=",1)[1].split(":")[0]
            if n not in ("NC","GND"): nets[n].add(sheet)
pos={"8":(56,95),"1":(6,64),"2":(30,64),"3":(56,64),"4":(86,40),"5":(112,40),"6":(62,12),"7":(28,12)}
W,H=17,22
fig,ax=plt.subplots(figsize=(40,28)); ax.set_xlim(-6,124); ax.set_ylim(0,112); ax.axis("off")
pair=collections.defaultdict(list)
order=["1","2","3","4","5","6","7","8"]
for n,s in nets.items():
    s=sorted(s,key=order.index)
    if len(s)<2: continue
    if n.startswith(("VDD","VB","VIN","VBUS","VOUT","VBGAP")):  # power: chain along flow
        for a,b in zip(s,s[1:]): pair[(a,b)].append(n)
    else:
        for a,b in itertools.combinations(s,2): pair[(a,b)].append(n)
cols=plt.cm.tab10.colors
for i,((a,b),ns) in enumerate(sorted(pair.items())):
    (x1,y1),(x2,y2)=pos[a],pos[b]; c=cols[i%10]
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="-",lw=2.5,color=c,alpha=.6,connectionstyle="arc3,rad=0.08"))
    mx,my=(x1+x2)/2,(y1+y2)/2
    ax.text(mx,my,"\n".join(textwrap.wrap(", ".join(sorted(ns)),40)),fontsize=9,ha="center",va="center",color=c,
            bbox=dict(fc="white",ec=c,lw=1.5,alpha=.95),zorder=5)
for k,(x,y) in pos.items():
    ax.add_patch(FancyBboxPatch((x-W/2,y-H/2),W,H,boxstyle="round,pad=0.4",fc="#f4f7fb",ec="#223",lw=2,zorder=3))
    ax.text(x,y+H/2-1,f"Sheet {k}: {title[k][:34]}",ha="center",va="top",fontsize=13,weight="bold",zorder=4,wrap=True)
    p=parts[k]; ncol=1 if len(p)<=24 else 2 if len(p)<=48 else 3
    per=-(-len(p)//ncol); fs=9 if ncol==1 else 7.5 if ncol==2 else 6.2
    for j in range(ncol):
        ax.text(x-W/2+0.6+j*W/ncol,y+H/2-3.6,"\n".join(p[j*per:(j+1)*per]),ha="left",va="top",fontsize=fs,family="monospace",zorder=4)
ax.text(58,110,"65 GHz Radar: whole-board connectivity (rev 0.5-draft, from system_topology.net)",ha="center",fontsize=24,weight="bold")
ax.text(58,106.5,"Boxes = schematic sheets with every part; lines = named nets between sheets (GND omitted; power nets chained along the supply path). "
        "PG-1 supervisor variant not yet chosen, so not shown.",ha="center",fontsize=12)
out=root/"docs/diagrams/system_connectivity.png"; fig.savefig(out,dpi=110,bbox_inches="tight"); print(out)
