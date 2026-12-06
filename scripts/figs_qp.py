import numpy as np, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":7,"axes.titlesize":7.4,"axes.labelsize":7,"xtick.labelsize":6.4,"ytick.labelsize":6.4,
  "legend.fontsize":6.2,"axes.edgecolor":"#333333","axes.linewidth":0.7,"axes.facecolor":"#ffffff","figure.facecolor":"#ffffff","savefig.facecolor":"#ffffff",
  "axes.grid":False,"mathtext.fontset":"dejavusans"})
BLUE="#1b5fa6";AMB="#e08a00";INK="#111111";RED="#c0392b";GRN="#2e7d32";GR="#8a8a8a"
order=["A10","A4","A7","A9","A1","A3","A5","A8","A6","A2"]
def save(f,n): f.savefig(f"figs/{n}.png",dpi=400,bbox_inches="tight",pad_inches=0.03);plt.close(f)

# ---------- Fig 1 (values recovered from the supplied raster; A2 marker hidden behind the legend in the source)
cert=[-17.32,-5.51,-11.00,-9.89,-4.62,-5.38,0.90,4.88,1.81,6.60]
ref =[ 2.46,-2.66, 2.27, 1.37,-2.20,-2.38,-5.40,-9.59,-6.75,-9.59]
mark=[-17.38,-15.13,-11.00,-9.89,-7.09,-5.39,-4.66,-1.04,1.80,None]
f,ax=plt.subplots(figsize=(3.3,2.75));x=np.arange(10);w=0.36
ax.axhspan(-20,0,color="#fbeceb",lw=0,zorder=0);ax.axhspan(0,8,color="#eef6ee",lw=0,zorder=0)
ax.bar(x-w/2,cert,w,color=BLUE,label=r"$M_{cert}$ (classical)",zorder=3);ax.bar(x+w/2,ref,w,color=AMB,label=r"$M_{refined}$ (refined)",zorder=3)
mx=[i for i,m in enumerate(mark) if m is not None]
ax.scatter(mx,[mark[i] for i in mx],s=22,c="white",edgecolors=INK,linewidths=1.0,zorder=5,label="minimum margin (ranking metric)")
ax.plot([9,9],[1.80,6.60],color=INK,lw=0.8,zorder=4);ax.scatter([9],[6.60],s=22,c="white",edgecolors=INK,linewidths=1.0,zorder=5)
ax.scatter([9],[1.80],s=10,marker="_",c=INK,zorder=5);ax.annotate("A2: range shown;\nvalue hidden behind\nlegend in source image",(9,3.2),xytext=(5.9,-15.5),fontsize=5.2,color="#333",ha="center",arrowprops=dict(arrowstyle="-",lw=0.5,color="#555"))
ax.axhline(0,color=RED,ls="--",lw=1.0,zorder=4)
for i,v in enumerate(cert): pass
ax.set_xticks(x);ax.set_xticklabels(order);ax.set_ylim(-19.5,8);ax.set_xlim(-0.6,9.6)
ax.set_ylabel("margin (years)");ax.set_xlabel("asset, sorted by minimum margin (most urgent first)")
ax.grid(axis="y",color="#d8d8d8",lw=0.5,zorder=1)
ax.text(9.55,-18.3,"exposed ($M<0$)",ha="right",fontsize=6,color=RED);ax.text(-0.5,7.0,"safe ($M>0$)",ha="left",fontsize=6,color=GRN)
h=[Line2D([0],[0],color=BLUE,lw=5),Line2D([0],[0],color=AMB,lw=5),Line2D([0],[0],marker="o",ms=4.6,mfc="white",mec=INK,ls="",mew=1),Line2D([0],[0],color=RED,ls="--",lw=1)]
ax.legend(h,[r"$M_{cert}$ (classical)",r"$M_{refined}$ (refined)","minimum margin (ranking)",r"$M=0$ boundary"],loc="upper center",bbox_to_anchor=(0.5,-0.22),ncol=2,frameon=False,columnspacing=1.0,handlelength=1.4)
save(f,"fig1_nominal")

# ---------- Fig 2
d=json.load(open("fig2.json"));Zg=np.linspace(5,20,30);Xg=np.linspace(1,10,30);Tg=np.linspace(1,30,30)
snap=lambda a:np.round(np.array(a)*45/2-0.5)*2/45+1/45  # nearest odd k/45
Tv=np.array([round((v*45+1)/2)*2-1 for v in d["T"]])/45;Zv=np.full(30,37/45);Xv=np.full(30,39/45)
f,axs=plt.subplots(3,1,figsize=(3.3,3.5),sharey=True)
for a,(g,v,lab,t,col) in zip(axs,((Zg,Zv,"Z (years)",r"Vary $Z\in[5,20]$",BLUE),(Xg,Xv,"X (years)",r"Vary $X\in[1,10]$",BLUE),(Tg,Tv,r"$T_{cert}$ (years)",r"Vary $T_{cert}\in[1,30]$",BLUE))):
    a.axhspan(0.8,1.05,color="#eef6ee",lw=0,zorder=0);a.axhline(0.8,color=GRN,ls="--",lw=0.9,zorder=2)
    a.plot(g,v,color=col,lw=1.6,marker="o",ms=2.2,zorder=3);a.set_ylim(0.55,1.0);a.set_xlabel(lab,labelpad=1);a.set_title(t,loc="left",pad=2,fontsize=6.8);a.grid(color="#dddddd",lw=0.5,zorder=1)
    a.text(g[-1],0.792 if len(set(v))==1 else 0.81,r"stability threshold $\tau=0.8$",ha="right",va="top" if len(set(v))==1 else "bottom",fontsize=5.6,color=GRN)
axs[0].text(12.5,0.86,r"$\tau=0.822$ (constant)",ha="center",fontsize=6,color=INK);axs[1].text(5.5,0.905,r"$\tau=0.867$ (constant)",ha="center",fontsize=6,color=INK)
axs[2].annotate(r"$\tau=0.689$ at $T_{cert}=1.0$",(1,0.689),xytext=(7.0,0.60),fontsize=6,arrowprops=dict(arrowstyle="->",lw=0.6),color=INK)
axs[2].annotate(r"$\tau=0.822$ at 16",(16,0.822),xytext=(17.5,0.9),fontsize=6,arrowprops=dict(arrowstyle="->",lw=0.6),color=INK)
axs[2].axvline(1.0,color=RED,ls=":",lw=1.0);axs[2].text(1.6,0.99,"threshold at 1.0",fontsize=5.6,color=RED,va="top")
for a in axs: a.set_ylabel(r"Kendall $\tau$ vs nominal")
f.tight_layout(pad=0.4,h_pad=0.8);save(f,"fig2_sensitivity")

# ---------- Fig 3, 4
P=np.load("P.npy");F=np.load("F.npy")
P=(P+ (1-P.T))/2;np.fill_diagonal(P,0.5)   # enforce P_ij+P_ji=1 (raster read error <0.006)
Fm=np.minimum(P,1-P)
def heat(M,cmap,vmin,vmax,cbl,name,fmt,mask_diag=False,figsize=(3.3,3.15)):
    f,ax=plt.subplots(figsize=figsize);A=np.ma.array(M,mask=np.eye(10,dtype=bool) if mask_diag else None)
    im=ax.imshow(A,cmap=cmap,vmin=vmin,vmax=vmax)
    if mask_diag:
        for i in range(10): ax.add_patch(Rectangle((i-.5,i-.5),1,1,fc="#e9e9e9",ec="none",hatch="////",lw=0))
    for i in range(10):
        for j in range(10):
            if mask_diag and i==j: continue
            v=M[i,j];c=im.cmap(im.norm(v));lum=0.299*c[0]+0.587*c[1]+0.114*c[2]
            ax.text(j,i,fmt(v),ha="center",va="center",fontsize=4.3,color="white" if lum<0.5 else "#111")
    ax.set_xticks(range(10));ax.set_xticklabels(order,rotation=45,ha="right",fontsize=6);ax.set_yticks(range(10));ax.set_yticklabels(order,fontsize=6)
    ax.set_xlabel("asset $j$ (column)");ax.set_ylabel("asset $i$ (row)")
    cb=f.colorbar(im,ax=ax,fraction=0.046,pad=0.03);cb.set_label(cbl,fontsize=6.4);cb.ax.tick_params(labelsize=5.8)
    return f,ax
f,ax=heat(P,"RdBu",0,1,r"$P_{ij}=P(A_i$ precedes $A_j)$","fig3",lambda v:"%.2f"%v)
save(f,"fig3_pairwise_P")
f,ax=heat(Fm,"viridis",0,0.5,r"$F_{ij}=\min(P_{ij},P_{ji})$","fig4",lambda v:"%.2f"%v,mask_diag=True)
i,j=2,3;ax.add_patch(Rectangle((j-.5,i-.5),1,1,fc="none",ec="#d62728",lw=1.4));ax.add_patch(Rectangle((i-.5,j-.5),1,1,fc="none",ec="#d62728",lw=1.4))
ax.text(9.4,-0.9,"max = 0.454 (A7, A9)",ha="right",fontsize=5.8,color="#d62728");save(f,"fig4_instability_F")

# ---------- Fig 5
C1=np.load("C1.npy");C2=np.load("C2.npy");D=np.load("D.npy").copy()
D[19,16:20]=[5,5,4,4]        # four cells hidden behind the legend in the source image
print("sums",C1.sum(),C2.sum(),D.sum(),"means",C1.mean(),C2.mean(),D.mean())
Xc=np.linspace(1,10,20);Zc=np.linspace(5,20,20);dx=Xc[1]-Xc[0];dz=Zc[1]-Zc[0]
ext=[Xc[0]-dx/2,Xc[-1]+dx/2,Zc[0]-dz/2,Zc[-1]+dz/2];Xn,Zn=3.5973,11.5696
f=plt.figure(figsize=(6.85,5.6))
gs=f.add_gridspec(3,2,height_ratios=[1,1,1.0],hspace=0.52,wspace=0.26,left=0.07,right=0.99,top=0.965,bottom=0.075)
def panel(spec,M,cmap,vmin,vmax,title,cbl,ann=True,fs=4.4,fmt=lambda v:"%d"%v,colspan=False):
    ax=f.add_subplot(spec);im=ax.imshow(M,origin="lower",extent=ext,cmap=cmap,vmin=vmin,vmax=vmax,aspect="auto")
    if ann:
        for i in range(20):
            for j in range(20):
                v=M[i,j];c=im.cmap(im.norm(v));lum=0.299*c[0]+0.587*c[1]+0.114*c[2]
                ax.text(Xc[j],Zc[i],fmt(v),ha="center",va="center",fontsize=fs,color="white" if lum<0.5 else "#111")
    ax.plot(Xn,Zn,marker="o",ms=5.5,mfc="white",mec=INK,mew=1.3,ls="",zorder=5,label=r"nominal ($\bar Z$=11.57, $\bar X$=3.60)")
    ax.set_title(title,loc="left",pad=2,fontsize=7);ax.set_xlabel("X (migration time, years)",labelpad=1);ax.set_ylabel("Z (CRQC horizon, years)",labelpad=1)
    cb=f.colorbar(im,ax=ax,fraction=0.04,pad=0.015);cb.set_label(cbl,fontsize=6);cb.ax.tick_params(labelsize=5.6);return ax
ones=np.ones((20,20))
a=panel(gs[0,0],ones,"viridis",0,1,"A. Classical Kendall $\\tau$ (stable at 1.000)",r"Kendall $\tau$",ann=False);a.text(5.5,16.5,r"$\tau=1.000$ in every cell",ha="center",fontsize=7,color=INK,bbox=dict(fc="white",ec="none",pad=1.5,alpha=0.85))
a.legend(loc="lower left",fontsize=5.4,frameon=True,framealpha=0.9)
b=panel(gs[0,1],ones,"viridis",0,1,"B. Refined Kendall $\\tau$ (stable at 1.000)",r"Kendall $\tau$",ann=False);b.text(5.5,16.5,r"$\tau=1.000$ in every cell",ha="center",fontsize=7,color=INK,bbox=dict(fc="white",ec="none",pad=1.5,alpha=0.85))
panel(gs[1,0],C1,"YlOrRd",0,10,"C1. Exposed count, classical (mean 7.56 of 10)","assets exposed (of 10)")
panel(gs[1,1],C2,"YlOrRd",0,10,"C2. Exposed count, refined (mean 7.60 of 10)","assets exposed (of 10)")
panel(gs[2,:],D,"PuBu",0,10,"D. Classification disagreement per cell (mean 4.84 of 10; 1,937 of 4,000 asset-cells)","assets classified differently",fs=4.6)
f.axes[0].figure.savefig("figs/fig5_joint_map.png",dpi=400,bbox_inches="tight",pad_inches=0.03);plt.close(f)
print("done")
