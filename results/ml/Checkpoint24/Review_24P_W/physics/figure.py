"""Render the matched 24P figure using only coordinates inside the review."""
import sys,io,csv,gzip
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from shape import make
root=Path(__file__).resolve().parent
navy='#152F48';teal='#00796F';slate='#526579';orange='#B9531F';line='#D0DBE4'
mpl.rcParams.update({'text.color':navy,'font.size':9,'font.family':'DejaVu Sans','axes.labelcolor':navy,'axes.edgecolor':slate,
    'xtick.color':navy,'ytick.color':navy,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','axes.linewidth':.8})
def txt(f,x,y,t,size=10,color=navy,bold=False,ha='left'):
    f.text(x,y,t,fontsize=size,weight='bold'if bold else 'normal',ha=ha,va='center',color=color)
def rows(path):
    return list(csv.DictReader(io.StringIO(gzip.decompress(path.read_bytes()).decode() if path.suffix=='.gz'else path.read_text('utf8'))))
def draw(dest):
    data=[r for r in rows(root/'screen.csv.gz')if r['outcome']=='load' and r['history']=='A' and r['effect'] in ('F-R_B','F-R_O')and r['unit']=='uV']
    hit={r['scenario']:r for r in rows(root.parent/'detection/tables/coordinates.csv')if r['case']=='D48_64_p0_h50'}
    p=sorted(set(int(r['parent']) for r in data))
    assert len(data)==len(p)*2 and p[0]==48 and hit
    f=plt.figure(figsize=(9.2,7.35))
    txt(f,.047,.956,'Internal wetting changes the orientation signal',16,navy,True)
    txt(f,.047,.915,'Simulated particles   /   History A   /   Same extracted charge, same final current   /   No voltage fit',9.2,slate)
    f.add_artist(plt.Line2D([.047,.955],[.892,.892],color=line,lw=1))
    txt(f,.047,.86,'A',11,teal,True);txt(f,.072,.86,'Lithium exchange at zero net current',10.5,navy,True)
    txt(f,.95,.86,'D48     ·     32³     ·     x = +2 μm face',9,slate,ha='right')
    cm=LinearSegmentedColormap.from_list('exchange',['#194982','#65A6CF','#F7F8F5','#F1AB75','#A1391E'])
    skeys=('FB','RB','FO','RO')
    for index,key in enumerate(skeys):
        sh=make(32,0,48,*key)
        with np.load(root/(key+'.npz'))as packet:arr=packet['zero_outer']
        arr=arr[arr[:,6]==0]
        ind=sh.ext[0][np.isclose(sh.ext[2][:,0],.5,atol=1e-10,rtol=0)]
        assert np.array_equal(sh.grain[ind],arr[:,4])
        y,z=sh.ix[ind,1:].T
        a=np.full((32,32),np.nan);labels=a.copy();a[y,z]=arr[:,9]*1e9;labels[y,z]=arr[:,4]
        assert np.nanmax(abs(a))<200
        ax=f.add_axes([.052+.23*index,.575,.205,.245])
        edges=sh.edges[1]*4
        mesh=ax.pcolormesh(edges,edges,np.ma.masked_invalid(a.T),cmap=cm,vmin=-200,vmax=200,shading='flat',edgecolors='face',lw=.1)
        ang=np.linspace(0,np.pi*2,361);q=np.c_[np.cos(ang),np.sin(ang)]
        outline=Polygon(q*1.94/np.sum(abs(q)**2.4,axis=1,keepdims=True)**(1/2.4),fc='none',ec=navy,lw=.65)
        ax.add_patch(outline);mesh.set_clip_path(outline)
        segments=[]
        for i,j in zip(y,z):
            if i<31 and np.isfinite(labels[i+1,j]) and labels[i+1,j]!=labels[i,j]:
                segments.append([[edges[i+1],edges[j]],[edges[i+1],edges[j+1]]])
            if j<31 and np.isfinite(labels[i,j+1]) and labels[i,j+1]!=labels[i,j]:
                segments.append([[edges[i],edges[j+1]],[edges[i+1],edges[j+1]]])
        ls=LineCollection(segments,colors=navy,lw=.45,alpha=.76)
        ax.add_collection(ls);ls.set_clip_path(outline)
        ax.set(aspect='equal',xlim=(-2,2),ylim=(-2,2))
        ax.axis('off')
        ax.set_title(key[0]+'  /  '+('blocked'if key[1]=='B'else 'wetted'),fontsize=9.5,weight='bold',color=navy,pad=1.3)
        if index==0:
            ax.plot([-1.91,-.91],[-1.93,-1.93],color=navy,lw=2.25,solid_capstyle='butt')
            ax.text(-1.93,-1.75,'1 μm',color=navy,fontsize=7.8,bbox=dict(facecolor='white',edgecolor='none',pad=.4))
    cax=f.add_axes([.327,.528,.346,.014])
    c=f.colorbar(mesh,cax=cax,orientation='horizontal',ticks=[-200,-100,0,100,200]);c.ax.tick_params(labelsize=8,length=2)
    c.outline.set_linewidth(.5)
    txt(f,.307,.532,'Inward',8.5,'#194982',True,'right');txt(f,.693,.532,'Outward',8.5,orange,True)
    txt(f,.50,.47,r'Normal lithium flux, $J_n$ (nmol m$^{-2}$ s$^{-1}$)',9,navy,ha='center')
    txt(f,.047,.406,'B',11,teal,True);txt(f,.072,.406,'End-of-charge orientation contrast',10.5,navy,True)
    txt(f,.525,.406,'C',11,teal,True);txt(f,.55,.406,'Can the signal be detected?',10.5,navy,True)
    ax=f.add_axes([.13,.143,.335,.188])
    for i,(w,color,sym,title)in enumerate([('B',slate,'o','Blocked'),('O',teal,'D','Wetted')]):
        for j,par in enumerate(p):
            r=next(q for q in data if int(q['parent'])==par and q['effect']=='F-R_'+w)
            x=[float(r[col])for col in ('p0','p1')]
            band=float(r['allowance'])
            y=len(p)-j-1+(.14 if i==0 else -.14)
            ax.errorbar(x[0],y,xerr=band,capthick=1,capsize=2,marker=sym,ms=4.7,mec=color,color=color,lw=1.15,label=title if j==0 else None)
            # Panel B displays p0, with placement movement included in the allowance.
    ax.set(yticks=range(len(p)),yticklabels=['D'+str(j) for j in reversed(p)],ylim=(-.5,len(p)-.5),xlabel=r'F $-$ R at 240 s (μV)')
    ax.axvline(0,lw=.9,color=navy)
    ax.grid(axis='x',lw=.5,color=line);ax.set_axisbelow(True);ax.tick_params(length=3,labelsize=8.2)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.015),ncol=2,frameon=False,fontsize=8.7,borderaxespad=0,handlelength=1.35)
    bx=f.add_axes([.671,.143,.193,.188])
    labels=['±5 μV','±20 μV','191 μV steps','Separate drift','Thermal shift','Combined']
    scen=['read5','read20','q191','separate','thermal','combined']
    txt(f,.748,.36,'D48 blocked',8.6,navy,True,'center')
    txt(f,.928,.36,'Min. |ΔV|',8.6,navy,True,'center')
    for j,(name,key)in enumerate(zip(labels,scen)):
        r=hit[key];y=len(labels)-1-j
        val,lo,hi=[float(r[col])*100 for col in ('nominal_hit','hit_lo','hit_hi')]
        color=teal if r['nominal_pass'] in ('1','True')else orange
        bx.plot([0,val],[y,y],lw=2.3,color=color,alpha=.36,solid_capstyle='round')
        bx.plot(val,y,'o',ms=4.6,mfc=color,mec=color)
        bx.errorbar(val,y,xerr=[[max(0.,val-lo)],[max(0.,hi-val)]],lw=.8,capsize=2,ecolor=navy)
        bx.text(1.32,y,('%.0f μV'%float(r['min_abs_delta_uV'])) if r['min_abs_delta_uV'] else '—',ha='center',va='center',fontsize=8.4,transform=bx.get_yaxis_transform(),color=navy)
    bx.set(yticks=range(len(labels)),yticklabels=labels[::-1],xticks=[0,40,80,100],xlim=(-1,104),ylim=(-.5,5.5),xlabel='Detection (%)')
    bx.tick_params(labelsize=8.2,length=3);bx.tick_params(axis='y',length=0,pad=5)
    bx.axvline(80,ls=(0,(3,2)),color=slate,lw=1,zorder=0)
    f.add_artist(plt.Line2D([.047,.955],[.070,.070],color=line,lw=1))
    txt(f,.047,.044,'B   64³, unshifted grid with numerical allowances.     C   4,096 trials per condition, 95% Wilson intervals and 80% target.',8.1,slate)
    for ext in ('pdf','svg','png'):
        f.savefig(dest/('orientation.'+ext),dpi=320,facecolor='white')
    plt.close(f)
if __name__=='__main__':draw(Path(sys.argv[1]))
