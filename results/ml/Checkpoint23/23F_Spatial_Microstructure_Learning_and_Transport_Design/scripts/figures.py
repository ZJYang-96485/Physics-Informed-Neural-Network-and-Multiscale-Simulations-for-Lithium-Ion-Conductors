"""Original journal and 16:9 presentation figures using only the qualified 23F tables."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
from matplotlib.collections import LineCollection

R=Path(__file__).resolve().parents[1]
D=R/"data"
FIG=R/"figures"
INK="#15181A"; RED="#C52829"; TEAL="#075E68"; BLUE="#375B7C"; GRAY="#53646C"
mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Arial","DejaVu Sans"],
    "text.color":INK,"axes.labelcolor":INK,"axes.edgecolor":INK,"xtick.color":INK,"ytick.color":INK,
    "axes.linewidth":1.35,"pdf.fonttype":42,"svg.fonttype":"none","savefig.facecolor":"white",
    "mathtext.fontset":"dejavusans"})

TITLES={
"Flagship_Figure_03_Spatial_Connectivity":"Reconnecting fast grains increases solid-state lithium transport",
"Design_01_Connectivity_and_Boundaries":"Boundary resistance weakens the benefit of a connected path",
"Learning_01_Independent_Spatial_Prediction":"Spatial descriptors distinguish otherwise matched geometries",
"Design_02_Robust_Architecture":"A connected architecture remains favorable across tested uncertainties",
"Design_03_Tensor_Class":"The preferred architecture depends on the intrinsic diffusion tensor",
}

def rd(name):
    return pd.read_csv(D/name)

def title(fig,name,slide):
    fig.get_layout_engine().set(rect=(.023,.021,.954,.884 if slide else .865))
    fig.text(.048,.953,TITLES[name],ha="left",va="top",fontweight="bold",fontsize=22 if slide else 14)

def panel(ax,tag,text,fs):
    ax.set_title(f"{tag}   {text}",loc="left",fontweight="bold",fontsize=fs,pad=8)

def quant(ax,fs,which="both"):
    ax.tick_params(which="major",direction="in",top=True,right=True,length=5.5,width=1.25,labelsize=fs-1)
    ax.tick_params(which="minor",direction="in",top=True,right=True,length=3.,width=.8)
    if which in ("both","x"):
        ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    if which in ("both","y"):
        ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.xaxis.label.set_size(fs)
    ax.yaxis.label.set_size(fs)
    ax.xaxis.label.set_weight("bold")
    ax.yaxis.label.set_weight("bold")
    plt.setp(ax.get_xticklabels()+ax.get_yticklabels(),weight="semibold")

def open_point(ax,x,y,**kwargs):
    return ax.scatter(x,y,facecolors="white",edgecolors=kwargs.pop("edgecolors",INK),linewidths=1.1,zorder=4,**kwargs)

def maps(ax,arr,lim,cmap,grain,fs,xis=True):
    im=ax.imshow(arr,origin="lower",extent=(0,1,0,1),cmap=cmap,vmin=lim[0],vmax=lim[1],interpolation="nearest")
    h,w=grain.shape
    y,x=np.where(grain[:,:-1]!=grain[:,1:])
    vertical=np.stack([np.stack(((x+1)/w,y/h),axis=1),np.stack(((x+1)/w,(y+1)/h),axis=1)],axis=1)
    y,x=np.where(grain[:-1,:]!=grain[1:,:])
    horizontal=np.stack([np.stack((x/w,(y+1)/h),axis=1),np.stack(((x+1)/w,(y+1)/h),axis=1)],axis=1)
    ax.add_collection(LineCollection(np.concatenate([vertical,horizontal]),colors="white",lw=.46,
                                    alpha=.52 if cmap=="cividis" else .19))
    ax.set(xticks=[0,.5,1],yticks=[0,.5,1],xlabel=r"$s/L$" if xis else "",ylabel=r"$t/L$")
    quant(ax,fs)
    ink=ax.text(.08,.07,r"$0.2L$",color="white",transform=ax.transAxes,fontsize=fs-2,weight="bold",va="bottom")
    from matplotlib import patheffects
    ink.set_path_effects([patheffects.withStroke(linewidth=2,foreground=INK)])
    ax.plot([.08,.28],[.055,.055],transform=ax.transAxes,color="white",lw=2.1,solid_capstyle="butt",
            path_effects=[patheffects.withStroke(linewidth=3.2,foreground=INK)])
    return im

def flagship(slide):
    name="Flagship_Figure_03_Spatial_Connectivity"
    f,a=plt.subplots(2,3,figsize=(16,9) if slide else (11,7.65),layout="constrained",
                     gridspec_kw={"width_ratios":[1,1,1.34]})
    title(f,name,slide)
    fs=12 if slide else 9
    src=json.loads((D/"Flagship3_Source_Cases.json").read_text())
    idx=src["axis"]
    arrays=[np.load(R/"runs/fe"/(x+"_fields.npz")) for x in src["ids"]]
    data=lambda q:keyed(q,idx)
    da,db=map(data,arrays)
    assert np.array_equal(arrays[0]["grain"],arrays[1]["grain"])
    supplied=[v["flux"] for v in (da,db)]
    top=float(np.ceil(np.quantile(np.concatenate([g.ravel() for g in supplied]),.985)*10)/10)
    kmin=min(float(g["local"].min()) for g in (da,db)); kmax=1.
    for j,x in enumerate((da,db)):
        im=maps(a[0,j],x["local"],(kmin,kmax),"cividis",x["grain"],fs)
        fl=maps(a[1,j],x["flux"],(0,top),"magma",x["grain"],fs)
        panel(a[0,j],("a" if j==0 else ""),"Connected texture" if j==0 else "Interrupted texture",fs)
        panel(a[1,j],("c" if j==0 else ""),"Connected flux field" if j==0 else "Interrupted flux field",fs)
    for im_,stations,caption in [(im,a[0,:2],r"$K_{ss}/D_{\rm ref}$"),(fl,a[1,:2],r"$|\mathbf{J}|L/(D_{\rm ref}\Delta c)$")]:
        cb=f.colorbar(im_,ax=stations,orientation="vertical",shrink=.81,pad=.023,fraction=.040,extend="max" if im_ is fl else "neither")
        cb.ax.tick_params(labelsize=fs-2,width=.75,length=3)
        cb.set_label(caption,fontsize=fs)
    x=a[0,2]
    bins=np.linspace(0,1,19)
    for u,c,typ,label in [(da,BLUE,"stepfilled","Connected"),(db,RED,"step","Interrupted")]:
        weight=np.full(u["local"].size,1/u["local"].size)
        x.hist(u["local"].ravel(),bins=bins,weights=weight,histtype=typ,color=c,lw=1.65,alpha=.41 if typ=="stepfilled" else 1,
               label=label)
    x.set(xlabel=r"Local $K_{ss}/D_{\rm ref}$",ylabel="Volume fraction",xlim=(0,1.02))
    quant(x,fs)
    panel(x,"b","Identical volume-weighted texture",fs)
    x.legend(loc="upper center",frameon=False,fontsize=fs-2)
    t=rd("Independent_Matched_Geometry_Contrasts.csv")
    t=t[t.partition.eq("test")&t.control.eq("interrupted")].groupby("parent")[["F_control","F_treated"]].mean()
    x=a[1,2]
    for _,v in t.iterrows():
        x.plot([0,1],[v.F_control,v.F_treated],color="#8798A0",lw=.9,alpha=.72)
        open_point(x,[0,1],[v.F_control,v.F_treated],s=28 if slide else 20)
    x.plot([0,1],[t.F_control.mean(),t.F_treated.mean()],lw=2.1,color=RED,zorder=5,marker="o",ms=4)
    x.set(xticks=[0,1],xticklabels=["Interrupted","Connected"],ylabel=r"Effective transport, $F$",xlim=(-.28,1.28))
    x.set_ylim(t.F_control.min()-.035,t.F_treated.max()+.061)
    quant(x,fs,"y")
    panel(x,"d","15 independent geometry parents",fs)
    x.text(.036,.96,r"Mean paired gain $\Delta F=0.112$",transform=x.transAxes,va="top",ha="left",
           fontsize=fs-1,fontweight="bold")
    return f

def keyed(z,axis):
    g=z["grain"]
    tensor=z["K"][:,axis,axis]
    value=tensor[g]
    q=np.linalg.norm(z["flux"],axis=-1)
    return {"local":value.T if axis==0 else value,"flux":q.T if axis==0 else q,"grain":g.T if axis==0 else g}

def boundaries(slide):
    name="Design_01_Connectivity_and_Boundaries"
    f,(a,b)=plt.subplots(1,2,figsize=(16,9) if slide else (9.7,4.65),layout="constrained")
    title(f,name,slide)
    fs=13 if slide else 9
    d=rd("Connectivity_Anisotropy_Boundary_Design_Map.csv")
    y=d.pivot(index="ratio",columns="beta",values="mean_delta_F")
    im=a.imshow(y.values,origin="lower",aspect="auto",cmap="cividis",vmin=0,vmax=.23)
    a.set(xticks=range(len(y.columns)),xticklabels=[f"{x:.2f}" for x in y.columns],yticks=range(len(y.index)),
          yticklabels=[f"{x:g}" for x in y.index],xlabel=r"Boundary resistance, $\beta$",ylabel=r"Intrinsic anisotropy, $r$")
    for k in range(len(y.index)):
        for j in range(len(y.columns)):
            u=y.values[k,j]
            a.text(j,k,f"{u:.3f}",ha="center",va="center",color="white" if u<.14 else INK,fontsize=fs-1)
    quant(a,fs,"none")
    panel(a,"a","Gain from reconnection",fs)
    cb=f.colorbar(im,ax=a,shrink=.83,pad=.06)
    cb.set_label(r"$\Delta F$ (connected minus interrupted)",fontsize=fs)
    q=rd("Connectivity_Transition.csv").pivot(index="parent",columns="blend",values="F")
    for _,one in q.iterrows():
        b.plot(q.columns,one,color="#9CAAB0",lw=1,alpha=.8)
    b.plot(q.columns,q.mean(),color=RED,lw=2.,label="Parent mean")
    open_point(b,q.columns,q.mean(),s=42)
    b.set(xlabel="Interruption bias in the assignment rule",ylabel=r"Effective transport, $F$")
    quant(b,fs)
    b.legend(frameon=False,fontsize=fs-1)
    panel(b,"b","Gradual interruption in six parents",fs)
    return f

def learning(slide):
    name="Learning_01_Independent_Spatial_Prediction"
    f,a=plt.subplots(1,3,figsize=(16,9) if slide else (11.5,4.85),layout="constrained")
    title(f,name,slide)
    fs=12 if slide else 8.4
    df=rd("Independent_Metrics.csv")
    names=["Hill","Grain graph","GP conventional","GP spatial","GP graph","GP spatial+graph","GP graph prior","XGBoost"]
    for ax,part,lab in zip(a,("test","held_family","dimension_transfer"),("Fresh 2D","Waisted 2D","2D to irregular 3D")):
        t=df[df.partition.eq(part)].set_index("model").loc[names]
        y=np.arange(len(names))
        ax.axvline(0,color=RED,lw=1.35)
        yerr=[t.gain_over_Hill-t.gain_CI_low,t.gain_CI_high-t.gain_over_Hill]
        ax.errorbar(t.gain_over_Hill,y,xerr=yerr,fmt="none",ecolor=GRAY,capsize=2.4,linewidth=1)
        open_point(ax,t.gain_over_Hill,y,edgecolors=TEAL,s=36 if slide else 22)
        ax.set(yticks=y,yticklabels=names if ax is a[0] else [],xlabel=r"MAE gain over Hill, $\log_{10}F$",ylim=(len(names)-.5,-.5))
        quant(ax,fs,"x")
        panel(ax,"abc"[list(a).index(ax)],f"{lab} · {t.parents.iloc[0]} parents",fs)
    return f

def robust(slide):
    name="Design_02_Robust_Architecture"
    f,(a,b)=plt.subplots(1,2,figsize=(16,9) if slide else (9.95,4.75),layout="constrained")
    title(f,name,slide)
    fs=13 if slide else 9
    d=rd("Robust_Qualified_Mesh_Replay.csv")
    for (label,g),color in zip(d.groupby("method"),(RED,GRAY,BLUE)):
        q=g.groupby("selection").best_robust.agg(["mean","min","max"])
        a.plot(q.index,q["mean"],label=label,color=color,lw=1.6)
        a.fill_between(q.index,q["min"],q["max"],alpha=.12,color=color)
        open_point(a,q.index,q["mean"],edgecolors=color,s=28)
    a.set(xlabel="Queried designs per policy",ylabel="Best lower-tail transport score",xticks=range(1,8))
    quant(a,fs,"y")
    a.legend(loc="lower right",frameon=False,fontsize=fs-1)
    panel(a,"a","Eight paired acquisition replays",fs)
    v=rd("Robust_Independent_Cases.csv")
    keep=["Bayesian robust","Matched mixed texture","Conventional radial"]
    t=v[v.selection_method.isin(keep)].pivot(index="parent",columns="selection_method",values="F").loc[:,keep]
    for _,w in t.iterrows():
        b.plot(range(len(keep)),w,color="#84959C",lw=1.2)
        open_point(b,range(len(keep)),w,s=27)
    y=rd("Robust_Selected_Architectures.csv").set_index("selection").loc[keep]
    open_point(b,range(len(keep)),y.robust,edgecolors=RED,s=74,marker="D",label="Mean of worst two scenarios")
    b.set(xlabel="Architecture",ylabel=r"Verified transport, $F$",xticks=range(3),
          xticklabels=["Connected","Matched mixed","Radially textured"],xlim=(-.28,2.28))
    quant(b,fs,"y")
    b.legend(frameon=False,loc="lower left",fontsize=fs-1)
    panel(b,"b","Fresh geometries and physical scenarios",fs)
    return f

def tensor(slide):
    name="Design_03_Tensor_Class"
    f,(a,b)=plt.subplots(1,2,figsize=(16,9) if slide else (9.8,4.8),layout="constrained")
    title(f,name,slide)
    fs=13 if slide else 9
    q=rd("Tensor_Class_Design_Contrasts.csv")
    order=["layered","channel","cubic","orthorhombic"]
    for i,(beta,g) in enumerate(q[q.control.eq("interrupted")].groupby("beta")):
        t=g.set_index("tensor_class").loc[order]
        x=np.arange(len(order))+(.10 if i else -.10)
        color=TEAL if i else INK
        a.errorbar(x,t.mean_delta_F,yerr=[t.mean_delta_F-t.CI_low,t.CI_high-t.mean_delta_F],
                   fmt="none",ecolor=color,capsize=3.,lw=1)
        open_point(a,x,t.mean_delta_F,edgecolors=color,label=rf"$\beta={beta:.2f}$",s=45)
    a.axhline(0,color=RED,lw=1.2)
    a.set(xticks=range(len(order)),xticklabels=["Basal\nlayered","Uniaxial\nchannel","Cubic\nisotropic","Three-axis\northorhombic"],
          ylabel=r"Mean connected gain, $\Delta F$",xlabel="Assumed crystal tensor")
    quant(a,fs,"y")
    panel(a,"a","Cartesian drive on matched grains",fs)
    a.legend(frameon=False,fontsize=fs-1)
    src=rd("Sensitivity_Spatial_Features_and_Transport.csv")
    radial=src[src.partition.eq("annular")]
    for i,(kind,g) in enumerate(radial.groupby("architecture")):
        stat=g.groupby("ratio").F.agg(["mean","min","max"])
        col=(RED,GRAY,INK)[i]
        b.plot(stat.index,stat["mean"],color=col,lw=1.5,label=kind.capitalize())
        b.fill_between(stat.index,stat["min"],stat["max"],color=col,alpha=.12)
        open_point(b,stat.index,stat["mean"],edgecolors=col,s=39)
    b.set(xlabel="Intrinsic diffusivity anisotropy",ylabel="Annular flux / isotropic annular flux",xticks=[4,10])
    quant(b,fs,"y")
    panel(b,"b","Outer-to-inner drive in a separate annulus",fs)
    b.legend(frameon=False,fontsize=fs-1)
    return f

def main():
    makers=[flagship,boundaries,learning,robust,tensor]
    for mode in ("Journal","Presentation"):
        for make,name in zip(makers,TITLES):
            f=make(mode=="Presentation")
            for fmt in ("pdf","svg","png"):
                f.savefig(FIG/mode/f"{name}.{fmt}",dpi=600)
            f.savefig(R/"runs"/f"Preview_{mode}_{name}.png",dpi=110)
            plt.close(f)
            print(mode,name,flush=True)

if __name__=="__main__":
    main()
