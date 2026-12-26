"""Recompute the two plots. Writes crossing.png in the current directory."""
from square import Block, np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt, font_manager
from matplotlib.patches import Rectangle

s, t = Block("B1+"), Block("B2-")
def f(g, a, b):
    p = (g, a, b)
    return s.solve(p)[0][0] - t.solve(p)[0][0]

def curves():
    g = np.linspace(.50,.55,51)
    left = []
    for a,b in [(0,.02),(0,0),(.02,0)]:
        left.append(([f(z,a,b) for z in g],brentq(lambda z:f(z,a,b),.50,.55)))
    # For fixed a the upper/lower curves are F(.50)=0 and F(.55)=0.
    # The latter enters the plot at b=0 only at a=a0.
    a0 = brentq(lambda a:f(.55,a,0),0,.10)
    xs, xt = np.linspace(0,.10,51), np.linspace(a0,.10,26)
    ys = [100*brentq(lambda b:f(.50,a,b),0,.10) for a in xs]
    yt = [0]+[100*brentq(lambda b:f(.55,a,b),0,.10) for a in xt[1:]]
    common = 100*brentq(lambda z:f(.50,z,z),0,.10)
    return g,left,100*xs,ys,100*xt,yt,common

def draw(data):
    g,left,xs,ys,xt,yt,common = data
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    cjk = next((f for f in ["Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC",
                            "PingFang SC","WenQuanYi Zen Hei"] if f in fonts),None)
    def tr(zh,en):
        return zh if cjk else en
    ink,muted,teal,rust = "#192f43","#43596d","#007974","#b54822"
    colors = [teal,ink,rust]
    plt.rcParams.update({"font.family":([cjk] if cjk else [])+["DejaVu Sans"],
        "font.size":11, "text.color":ink,"axes.labelcolor":ink,
        "axes.edgecolor":"#b9c8d3","xtick.color":muted,"ytick.color":muted,
        "axes.spines.right":False,"axes.spines.top":False,"axes.linewidth":.8,
        "xtick.major.size":0,"ytick.major.size":0,"mathtext.fontset":"dejavusans"})
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12.8,5.65))
    fig.subplots_adjust(left=.074,right=.975,top=.76,bottom=.17,wspace=.23)
    fig.text(.055,.915,tr("两类跨边界键对 4×4 方格能级交叉的影响相反",
                        "Opposite shifts of the level crossing on a 4×4 square"),
             weight="bold",size=18)
    ax.set_title(tr("在开边界上补入 2% 的耦合","Adding 2% of either coupling"),
                 loc="left",weight="bold",pad=24)
    ax.set(xlim=(.50,.55),ylim=(-.08,.08))
    ax.set_xticks(np.linspace(.50,.55,6))
    ax.set_yticks(np.linspace(-.08,.08,5))
    ax.grid(axis="y",color="#dfE6eb",lw=.8)
    ax.axhline(0,color="#718495",lw=1)
    ax.set_xlabel(r"$g=J_2/J_1$",labelpad=7)
    ax.set_ylabel(r"$(E_s-E_t)/J_1$",labelpad=6)
    names = [tr("只补对角","Diagonals"),tr("开边界","Open"),tr("只补最近邻","Nearest")]
    for (y,cross),color,label,style in zip(left,colors,names,["--","-",":"]):
        ax.plot(g,y,color=color,label=label,ls=style,lw=2.5)
        ax.scatter(cross,0,c=color,edgecolor="white",s=52,zorder=5)
        offset = -22 if color == ink else 12
        ax.annotate(f"{cross:.5f}",(cross,0),xytext=(0,offset),textcoords="offset points",
                    ha="center",size=10,color=color,weight="bold",
                    bbox=dict(fc="white",ec="none",pad=.8,alpha=.95))
    ax.legend(ncol=3,frameon=False,loc="lower left",bbox_to_anchor=(0,1),
              handlelength=2,fontsize=9.5,borderaxespad=0,columnspacing=1.6)
    bx.set_title(tr("固定跨边界耦合比例后，交叉是否保留？",
                    "Does the crossing survive?"),loc="left",weight="bold",pad=24)
    bx.text(0,1.02,tr("考察区间","Coupling interval")+r"   $0.50<g<0.55$",
            transform=bx.transAxes,size=10,color=muted)
    bx.set(xlim=(0,10),ylim=(0,10))
    bx.set_xlabel(tr("跨边最近邻键相对","Nearest wrap bonds relative to")+r" $J_1$ "+tr("的比例 ","")+r"$a$  (%)",labelpad=7)
    bx.set_ylabel(tr("跨边对角键相对","Diagonal wrap bonds relative to")+r" $J_2$ "+tr("的比例 ","")+r"$b$  (%)",labelpad=6)
    bx.set_facecolor("#eef2f6")
    bx.fill_between(xs,ys,10,color="#c7e9e3")
    bx.fill_between(xt,0,yt,color="#f9dac8")
    bx.plot(xs,ys,color=teal,lw=2)
    bx.plot(xt,yt,color=rust,lw=2)
    bx.plot([2,10],[2,10],ls=(0,(2,3)),color=muted,lw=1.25)
    bx.scatter(common,common,color=ink,s=38,edgecolors="white",lw=.7,zorder=5)
    bx.annotate(tr("同步","Equal")+f"  {common:.3f}%",xy=(common,common),xytext=(8.45,6.60),
                arrowprops=dict(arrowstyle="->",color=ink,shrinkB=5),fontsize=10,ha="center")
    bx.text(2.55,8.1,tr("最低激发为单重态","Singlet lower"),ha="center",c=teal,weight="bold")
    bx.text(5.25,3.7,tr("恰好交叉一次","One crossing"),ha="center",c=ink,weight="bold")
    bx.annotate(tr("最低激发为三重态","Triplet lower"),xy=(8.98,.72),xytext=(8.2,2.75),
                arrowprops=dict(arrowstyle="->",color=rust),ha="center",c=rust,fontsize=10)
    bx.add_patch(Rectangle((0,0),2,2,facecolor="none",ec=ink,lw=1.3,ls="--"))
    bx.text(1,1,"2%",ha="center",va="center",fontsize=11,weight="bold")
    for (u,v),label,d,clr in [((0,ys[0]),"3.302%",(8,-13),teal),((xt[0],0),"6.376%",(-42,9),rust)]:
        bx.scatter(u,v,color=clr,s=32,zorder=4,clip_on=False)
        bx.annotate(label,(u,v),xytext=d,textcoords="offset points",color=clr,fontsize=10)
    fig.text(.055,.027,tr("左图三组参数取自右图虚线框的三个角。右图绿线和橙线分别表示交叉落在 g = 0.50 和 0.55。",
             "The three cases at left are corners of the dashed box. The green and orange curves mark crossings at g = 0.50 and 0.55."),
             fontsize=9.5,color=muted)
    fig.savefig("crossing.png",dpi=165,facecolor="white")

if __name__=="__main__":
    draw(curves())
