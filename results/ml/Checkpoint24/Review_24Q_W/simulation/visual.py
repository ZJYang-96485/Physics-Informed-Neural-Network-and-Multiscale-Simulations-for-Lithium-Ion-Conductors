"""Portable journal figures from the supplied physics evidence. Pass a new output folder."""
from location import *
import csv
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.patches import Rectangle,Polygon
from matplotlib.ticker import MultipleLocator,AutoMinorLocator,MaxNLocator
import project as pr
import surface
import planes
ink='#122e44';teal='#007a76';rust='#b4471e';blue='#305d9f';slate='#465f74';gray='#c6d6df'
slow=['#3876a9','#e2a43c','#289889']
grains=['#5896a7','#e38a46','#826bb0','#e7ca65','#8babb3','#4f7298','#58af98','#c56151','#a6b975']
mpl.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink,
  'axes.edgecolor':ink,'axes.titlecolor':ink,'axes.titleweight':'bold','axes.titlelocation':'left',
  'axes.titlesize':10,'axes.linewidth':.85,'xtick.direction':'in','ytick.direction':'in',
  'xtick.color':ink,'ytick.color':ink,'xtick.top':True,'ytick.right':True,'xtick.major.width':.85,
  'ytick.major.width':.85,'xtick.minor.width':.6,'ytick.minor.width':.6,'pdf.fonttype':42,
  'svg.fonttype':'none','axes.unicode_minus':True,'image.composite_image':False,'pdf.compression':9})
def head(fig,t,sub):
    fig.text(.048,.951,t,fontsize=15,weight='bold')
    fig.text(.049,.912,sub,fontsize=9.1,color=slate)
def fmt(fig,x,y,letter,title,fs=10):
    fig.text(x,y,letter,color=teal,weight='bold',size=fs+1)
    fig.text(x+.024,y,title,weight='bold',size=fs)
def save(fig,folder,name):
    if folder is None:return fig
    f=Path(folder)/(name+'.pdf')
    assert not f.exists()
    f.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(f,dpi=345,metadata={'CreationDate':None})
    print(f,f.stat().st_size);plt.close(fig)
def dim(ax,a,b,s,shift=(0,0),rot=0,fs=8):
    ax.annotate('',xy=a,xytext=b,arrowprops=dict(arrowstyle='<->',shrinkA=0,shrinkB=0,color=ink,lw=.85,mutation_scale=8))
    ax.text(*((np.array(a)+b)*.5+shift),s,ha='center',va='center',fontsize=fs,rotation=rot,backgroundcolor='white')
def structure(folder=None):
    fig=plt.figure(figsize=(8.7,6.85))
    head(fig,'One grain network, two diffusion-axis assignments','D48    /    Synthetic particle    /    64 cells across 4 µm    /    The slot geometry is identical in every treatment.')
    view=pr.camera(915);sh=patch(64,0,48,'F','O')
    j,a=pr.sample(view,sh)
    ids=sh.grain[a];axes=shape.sites(48)[1]
    for i,(name,title) in enumerate(zip(['grain','F','R'],['Nine grains','F   ·   geometry rule','R   ·   seeded draw'])):
        x=.036+.318*i;fmt(fig,x+.012,.848,'abc'[i],title)
        ax=fig.add_axes([x,.525,.302,.308])
        val=ids if not i else axes[name][ids]
        col=grains if not i else slow
        pr.paint(ax,view,j,val,colors.ListedColormap(col),colors.BoundaryNorm(np.arange(len(col)+1)-.5,len(col)),True)
        if i==0:
            base=np.array([2.15,1.55])
            for c,vec in zip('xyz',pr.uv(np.eye(3))):
                p=base+.63*vec
                ax.annotate('',xy=p,xytext=base,arrowprops=dict(arrowstyle='-|>',shrinkA=0,shrinkB=0,color=ink,lw=.9,mutation_scale=7))
                ax.text(*(base+.88*vec),c,ha='center',va='center',size=8)
            ax.plot([1.39,2.39],[-2.25]*2,color=ink,lw=2,solid_capstyle='butt')
            ax.text(1.89,-2.08,'1 µm',ha='center',fontsize=8)
    fig.text(.049,.494,'Colors identify grains',size=8.7,color=slate)
    fig.text(.365,.494,'Slow axis',size=9,weight='bold')
    for j,c in enumerate(slow):
        x=.49+.067*j;fig.add_artist(Rectangle((x,.493),.015,.018,transform=fig.transFigure,facecolor=c))
        fig.text(x+.021,.494,'xyz'[j],size=9)
    fig.text(.713,.494,r'$D_{\mathrm{slow}}/D_{\mathrm{fast}} = 1/8$',size=10)
    # Orthogonal sections depict exact slot dimensions and true port boundary.
    fmt(fig,.048,.424,'d','End section at x = 0')
    ax=fig.add_axes([.025,.058,.303,.345]);ax.set_aspect('equal');ax.set_axis_off()
    ell=pr.arc(1000).T
    pts=ell[(ell[:,0]<0)|(abs(ell[:,1])>.125)]
    a=float(shape.lim(.125/4)*4)
    outline=np.vstack(([a,.125],pts,[a,-.125],[-.25,-.125],[-.25,.125],[a,.125]))
    ax.fill(*outline.T,color='#d8e8ee',ec=ink,lw=1)
    ax.plot(*outline[-4:].T,color=rust,lw=1.8)
    dim(ax,(-1.94,-2.33),(1.94,-2.33),'3.88 µm')
    ax.plot([-.25,-.25],[-.12,-.98],color=slate,lw=.6,ls='--')
    dim(ax,(-.25,-.77),(1.94,-.77),'2.19 µm',fs=7.5)
    ax.plot([1.94,1.94],[-.12,-.98],color=slate,lw=.6,ls='--')
    ax.annotate('0.25 µm',xy=(1.0,.125),xytext=(.39,.79),size=8,arrowprops=dict(arrowstyle='->',color=ink,lw=.8))
    ax.text(-2.22,1.85,'z ↑',size=8);ax.text(1.57,-1.83,'y →',size=8)
    ax.set_xlim(-2.55,2.62);ax.set_ylim(-2.69,2.2)
    fmt(fig,.356,.424,'e','Side view from +y')
    ax=fig.add_axes([.336,.058,.297,.345]);ax.set_aspect('equal');ax.set_axis_off()
    ax.add_patch(Rectangle((-2,-1.94),4,3.88,facecolor='#d8e8ee',edgecolor=ink,lw=1))
    for x in [-2,1.80957472714]:
        ax.add_patch(Rectangle((x,-1.94),.19042527286,3.88,facecolor='#7693b5',ec=ink,lw=.6))
    ax.add_patch(Rectangle((-1.5,-.125),3,.25,facecolor='white',edgecolor=rust,lw=1.4))
    dim(ax,(-2,-2.33),(2,-2.33),'4.00 µm')
    dim(ax,(-1.5,.47),(1.5,.47),'3.00 µm')
    ax.text(0,1.3,'Slot opening',size=8.6,ha='center',weight='bold',color=rust)
    ax.text(0,-1.2,'P  or  N',size=9,ha='center',weight='bold')
    for x in (-1,1):
        ax.annotate('',xy=(1.91*x,-1.05),xytext=(x*.69,-1.05),arrowprops=dict(arrowstyle='->',color=ink,lw=.8))
    ax.text(-2.,2.12,'← x',size=8);ax.text(1.55,2.12,'z ↑',size=8)
    ax.set_xlim(-2.5,2.5);ax.set_ylim(-2.69,2.25)
    fmt(fig,.662,.424,'f','Reactive area (µm²)')
    ax=fig.add_axes([.72,.153,.237,.233])
    for i,(label,outer,slot) in enumerate([('B',T,0),('O',T,SV),('S',T-SV,SV),('P, N',T-SV,SV),('Sham',T-SV,0)]):
        ax.barh(4-i,outer,height=.6,color=blue);ax.barh(4-i,slot,left=outer,height=.6,color=rust)
    ax.set_yticks(range(5),['Sham','P, N','S','O','B'])
    ax.axvline(T,ls='--',lw=.85,color=ink)
    ax.spines[['right','top','left']].set_visible(False);ax.tick_params(axis='x',top=False,direction='out',labelsize=8)
    ax.tick_params(axis='y',length=0,labelsize=8);ax.set_xlim(0,92);ax.set_xticks([0,30,60,90])
    fig.text(.716,.077,'■  Exterior',color=blue,weight='bold',size=8)
    fig.text(.85,.077,'■  Slot',color=rust,weight='bold',size=8)
    fig.text(.049,.017,'P and N block opposite caps in separate runs. S spreads the same loss over all exterior faces.',size=8.5,color=slate)
    return save(fig,folder,'01_structure')

def scale(fig,rect,cmap,norm,label,bins=4):
    ax=fig.add_axes(rect)
    b=fig.colorbar(mpl.cm.ScalarMappable(norm,cmap),cax=ax,orientation='horizontal')
    b.locator=MaxNLocator(nbins=bins,min_n_ticks=3)
    b.update_ticks()
    if isinstance(norm,colors.AsinhNorm):
        b.set_ticks([-.3,-.05,-.005,0,.005,.05,.3],labels=['−0.30','−0.05','−0.005','0','0.005','0.05','0.30'])
        b.minorticks_off()
    b.outline.set_linewidth(.6);b.ax.tick_params(labelsize=8,direction='out',length=3)
    ax.set_title(label,fontsize=9,weight='normal',pad=6,loc='center')
def interface(folder=None,source=None):
    fig=plt.figure(figsize=(8.75,6.05))
    head(fig,'Location redistributes current at fixed total area','Reactive patches only    /    F assignment    /    History A at 240 s before interruption    /    64³ base grid')
    view=pr.camera(733);arrays={};cc=[];jj=[]
    data,fp=(surface.load(),ROOT/'faces.npz') if source is None else source
    with np.load(fp,allow_pickle=False)as z:
        for k in z.files:
            sh,pt,sl,A,j,c,y=surface.recover(k,z[k],data[k]['events'][2])
            ix,own=pr.sample(view,sh,True);q=1.e6*j/s.F
            arrays[k]=(ix,q,c/1.e3,y)
            cc.extend([min(c/1e3),max(c/1e3)]);jj.extend([min(q),max(q)])
    print('surface range',min(jj),max(jj),min(cc),max(cc))
    # Linear scales include every face, even on the back side. No lighting on values.
    fj=mpl.colormaps['magma'] if min(jj)>=0 else mpl.colormaps['RdBu_r']
    nj=colors.Normalize(0,max(jj)) if min(jj)>=0 else colors.TwoSlopeNorm(0,min(jj),max(jj))
    fc=mpl.colormaps['viridis'];nc=colors.Normalize(min(cc),max(cc))
    titles=['Blocked   ·   flux','Swap   ·   flux','Blocked   ·   Li','Swap   ·   Li']
    for i,(title,c)in enumerate(zip(titles,'abcd')):
        fmt(fig,.074+.232*i,.836,c,title,fs=9)
    for p,y in [(48,.507),(240416,.21)]:
        fig.text(.038,y+.15,'D'+str(p),rotation=90,ha='center',va='center',size=10,weight='bold')
        for i,mask in enumerate('BSBS'):
            ix,q,c,a=arrays[key(p,mask,'F','A',64,0,1)]
            x=.06+.232*i
            ax=fig.add_axes([x,y+.034,.225,.273])
            if i<2:pr.paint(ax,view,ix,q,fj,nj)
            else:pr.paint(ax,view,ix,c,fc,nc)
            msg=(f"Slot current   {a['slot_fraction']*100:.1f}%" if i<2 else f"Mean   {a['weighted_mean_c']*.001:.3f} M")
            fig.text(x+.112,y+.015,msg,size=8,ha='center',color=slate)
    scale(fig,[.095,.117,.38,.02],fj,nj,r'Outward Li flux, $j/F$ (µmol m$^{-2}$ s$^{-1}$)')
    scale(fig,[.56,.117,.38,.02],fc,nc,r'Surface concentration (mol L$^{-1}$)')
    fig.text(.051,.02,'Gray marks inactive slot walls. Each exterior patch retains 79.99% access in S. Surface means use reactive area.',fontsize=8.3,color=slate)
    return save(fig,folder,'02_surface')
def section(folder=None):
    fig=plt.figure(figsize=(8.85,8.7))
    head(fig,'Signed transfer across the middle of the particle','History A    /    F assignment    /    Loaded at 240 s    /    B blocked and S distributed swap at 74.843 µm²')
    x=np.array(shape.axis(64,0,[-.0625]))*4
    z=np.array(shape.axis(64,0,[-.03125,.03125]))*4
    with np.load(ROOT/'planes.npz',allow_pickle=False)as f:
        data={k:f[k] for k in f.files if '_SF_'in k or '_BF_' in k}
    pp=np.array([v for k,v in data.items() if k.endswith('plane')])
    high=np.nanmax(abs(pp[:,2]))*1e6;lo=np.nanmin(pp[:,1])*.001;hi=np.nanmax(pp[:,1])*.001
    print('sections',high,lo,hi)
    cm=[mpl.colormaps['RdBu_r'],mpl.colormaps['viridis']];norm=[colors.AsinhNorm(.003,-high,high),colors.Normalize(lo,hi)]
    for i,t in enumerate(['B   ·   signed flux','S   ·   signed flux','B   ·   Li','S   ·   Li']):
        fmt(fig,.073+i*.235,.855,'abcd'[i],t,9.4)
    for (p,y) in [(48,.632),(240416,.39)]:
        fig.text(.014,y+.095,'D'+str(p),size=9.5,rotation=90,ha='center',va='center',weight='bold')
        for i,m in enumerate('BSBS'):
            k=key(p,m,'F','A',64,0,1)
            g,c,j,_,a=data[k+'_plane']
            ax=fig.add_axes([.069+i*.235,y,.193,.198])
            val=j*1e6 if i<2 else c/1000
            mesh=ax.pcolormesh(x,z,val.T,cmap=cm[i//2],norm=norm[i//2],rasterized=True)
            # Clip cut cells to the analytical contour shared by all views.
            edge=Polygon(pr.arc(800).T,transform=ax.transData,closed=True)
            mesh.set_clip_path(edge)
            ax.set_aspect('equal');ax.set(xlim=(-2,2),ylim=(-2,2),xticks=[-2,0,2],yticks=[-2,0,2])
            ax.tick_params(labelsize=7,pad=2,length=3,labelleft=i==0,labelbottom=p==240416)
            ax.xaxis.set_minor_locator(MultipleLocator(.5));ax.yaxis.set_minor_locator(MultipleLocator(.5))
            if i==0:ax.set_ylabel(r'$z$ (µm)',size=8,labelpad=0)
            if p==240416:ax.set_xlabel(r'$y$ (µm)',size=8,labelpad=1)
    scale(fig,[.077,.30,.407,.016],cm[0],norm[0],r'$J_x$ (µmol m$^{-2}$ s$^{-1}$)   ·   asinh scale, +x positive')
    scale(fig,[.547,.30,.407,.016],cm[1],norm[1],r'Cell concentration (mol L$^{-1}$)')
    fmt(fig,.066,.225,'e','Prescribed layer current',9.5)
    fmt(fig,.369,.225,'f','Predicted potential rise',9.5)
    fmt(fig, .697,.225,'g','Swap minus blocked',9.5)
    axes=[fig.add_axes([.074+i*.318,.078,.246,.127])for i in range(3)]
    for p,col in [(48,blue),(240416,rust)]:
        a,b=[data[key(p,m,'F','A',64,0,1)+'_trace'] for m in 'BS']
        for z,ls in zip([a,b],['-',(0,(3,2))]):
            axes[1].plot(z[:,0],z[:,2]-4000,ls=ls,color=col,lw=1.15)
        axes[2].plot(a[:,0],1000*(b[:,2]-a[:,2]),lw=1.3,color=col,label='D'+str(p))
    axes[0].step([0,90,180,240,360],[1,.25,.5,0,0],where='post',color=ink,lw=1.45)
    axes[0].set_ylim(-.05,1.07);axes[0].set_yticks([0,.5,1])
    axes[1].legend(handles=[mpl.lines.Line2D([],[],color=ink,lw=1,ls=l,label=s0)for l,s0 in [('-','B'),('--','S')]],loc='lower right',frameon=False,fontsize=7)
    axes[2].legend(loc='best',frameon=False,fontsize=7)
    for ax,unit in zip(axes,['Current (mA)','Rise (mV)','ΔV (µV)']):
        ax.set_xlim(0,360);ax.set_xticks([0,120,240,360]);ax.tick_params(labelsize=7)
        ax.set_xlabel('Time (s)',size=8,labelpad=1);ax.set_ylabel(unit,size=8,labelpad=2)
        ax.xaxis.set_minor_locator(MultipleLocator(30));ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    fig.text(.055,.01,'Flux enters x = 0 from the negative side. Li is sampled at x = −31.25 nm. The slot and exterior are blank.',size=8.3,color=slate)
    return save(fig,folder,'03_section')

def readcsv(f):
    return list(csv.DictReader(io.StringIO(gzip.decompress(f.read_bytes()).decode())))
def decision(folder=None):
    fig=plt.figure(figsize=(9.35,6.85))
    head(fig,'Does redistributing the same area narrow the F–R gap?','Loaded at 240 s    /    74.843 µm² active area    /    Markers show placement 0 and bars include both 64³ placements.')
    ids=[48,240416,240415,240417]+json.loads((ROOT/'exposure.json').read_bytes())['selected']
    raw=readcsv(ROOT/'margins.csv.gz')
    raw=[q for q in raw if q['mask'] in 'SPN']
    lim=(min(-12,min(float(q['lower']) for q in raw))-11,max(float(q['upper'])for q in raw)+11)
    for i,(m,col,sym,lab)in enumerate(zip('SPN',[teal,rust,blue],['o','D','s'],['Distributed loss','+x cap removed','−x cap removed'])):
        x=.055+i*.228
        fig.add_artist(mpl.lines.Line2D([x],[.864],marker=sym,ls='',color=col,ms=6,transform=fig.transFigure))
        fig.text(x+.014,.857,lab,color=col,size=9,weight='bold')
    fig.add_artist(mpl.lines.Line2D([.744],[.864],marker='o',ls='',mfc='white',mec=ink,ms=6,transform=fig.transFigure))
    fig.text(.759,.857,'Unresolved',size=9)
    for i,h in enumerate('AB'):
        x=.125+i*.455
        fmt(fig,x,.795,'ab'[i],'History '+h+'    ·    '+('1.00 → 0.25 → 0.50 mA' if not i else '0.25 → 1.00 → 0.50 mA'),9.8)
        ax=fig.add_axes([x,.164,.378,.603])
        ax.axvspan(lim[0],0,color='#f6f0eb')
        ax.axvline(0,color=ink,lw=1)
        for p in set(ids):
            idx=7-ids.index(p)
            if idx<7:ax.axhline(idx+.5,color=slate if idx==3 else gray,lw=.95 if idx==3 else .48,ls='-' if idx!=3 else '--')
        for q in raw:
            if q['history']!=h:continue
            j='SPN'.index(q['mask']);col=[teal,rust,blue][j]
            y=7-ids.index(int(q['parent']))+[.236,0,-.236][j]
            a,b,c=[float(q[k]) for k in ['S0','lower','upper']]
            ax.plot([b,c],[y,y],lw=1.23,color=col,solid_capstyle='round')
            ax.plot([b,c],[y,y],marker='|',ms=4.5,color=col,lw=0,mew=.9)
            ax.plot(a,y,['o','D','s'][j],mfc='white'if q['decision']=='unresolved'else col,mec=col,mew=1.2,ms=5)
        ax.set_yticks(range(8),['D'+str(p) for p in ids[::-1]]if not i else ['']*8)
        ax.set_xlim(*lim);ax.set_ylim(-.55,7.55)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=6,steps=[1,2,2.5,5,10]))
        ax.xaxis.set_minor_locator(AutoMinorLocator(2));ax.tick_params(labelsize=8)
        ax.tick_params(axis='y',length=0,pad=6)
        ax.set_xlabel(r'Gap reduction, $|\Delta_{\mathrm{B}}|-|\Delta_{\mathrm{swap}}|$ (µV)',size=9.3,labelpad=5)
    for y,t in [(.61,'Exposed'),(.315,'Unseen')]:
        fig.text(.532,y,t,size=8.9,rotation=90,ha='center',va='center',color=slate,weight='bold')
    fig.text(.05,.057,'A positive lower endpoint supports shrinkage. Negative values indicate a wider orientation gap.',size=9,weight='bold')
    fig.text(.05,.021,'Each bar combines mesh, time step, placement and solver checks. Both histories use the same eight networks.',size=8.4,color=slate)
    return save(fig,folder,'04_location')
def observer(folder=None):
    fig=plt.figure(figsize=(9.3,6.85))
    head(fig,'Drift can imitate a change in the orientation gap','Hypothetical instruments    /    Two runs per arm    /    4,096 trials per scenario    /    95% Wilson limits')
    D=ROOT.parent/'detection'
    thresholds=readcsv(D/'thresholds.csv.gz')
    sig=[r for r in readcsv(D/'signals.csv.gz') if r['reverse']=='0']
    fmt(fig,.054,.814,'a','Worst null false-call limit (%)')
    fmt(fig,.545,.814,'b','Correct-direction limit (%)')
    c=[blue,teal,rust]
    ax=fig.add_axes([.209,.377,.286,.405]);levels=['fixed','balanced','balanced_ref']
    opts=['read5','hidden','moving','specimen','q191','combined','combined_moving']
    names=['Fine read','Persistent step','Moving step','Specimen drift','191 µV grid','Combined','Combined + move']
    for i,l in enumerate(levels):
        x=.07+i*.3
        fig.add_artist(mpl.lines.Line2D([x],[.865],marker=['o','s','D'][i],ls='',mec=c[i],mfc=c[i],ms=6,transform=fig.transFigure))
        fig.text(x+.015,.859,['Fixed channels','Balanced channels','Balanced + witness'][i],size=9.2,color=c[i],weight='bold')
        for j,o in enumerate(opts):
            y=6-j+.225*(1-i)
            e=max(float(r['worst_null_upper']) for r in thresholds if r['scenario']==o and r['design']==l)
            ax.plot(e*100,y,marker=['o','s','D'][i],ls='',mec=c[i],mfc=c[i],ms=4.5)
    ax.set_yticks(range(7),names[::-1]);ax.set_ylim(-.5,6.5);ax.tick_params(axis='y',length=0,pad=5,labelsize=8.3)
    for y in np.arange(.5,6):ax.axhline(y,lw=.5,color=gray)
    ax.set_xlim(.052,140);ax.set_xscale('log');ax.set_xticks([.1,1,5,20,100],['0.1','1','5','20','100'])
    ax.axvline(5,color=ink,lw=.85,ls='--');ax.tick_params(axis='x',labelsize=8)
    ax.set_xlabel('Upper limit across all nulls (%)',fontsize=8.3)
    ax=fig.add_axes([.606,.377,.35,.405]);ax.axhline(80,color=ink,lw=1,ls='--')
    ax.annotate('80% gate',xy=(.955,.735),xycoords='axes fraction',ha='right',size=8)
    for code,col,marker,lab in [('read5',teal,'o','Fine read'),('q191',blue,'s','191 µV grid'),('combined',rust,'^','Combined')]:
        for q in sig:
            if q['design']!='balanced_ref' or q['placement']!='0' or q['scenario']!=code:continue
            ax.plot(abs(float(q['truth_uV'])),float(q['low'])*100,marker,mec=col,mfc=col if int(q['parent'])>=240418 else 'white',ms=5.3,mew=1.05)
        ax.plot([],[],marker,ms=5,mfc=col,mec=col,label=lab)
    ax.set_ylim(-3,104);ax.set_yticks([0,20,40,60,80,100]);ax.set_xlim(left=0);ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.tick_params(labelsize=8);ax.set_xlabel('Simulated magnitude of gap change (µV)',size=8.3)
    ax.set_ylabel('Lower limit (%)',size=8.5)
    ax.legend(loc='center',bbox_to_anchor=(.47,.52),frameon=False,fontsize=8.4)
    fmt(fig,.054,.256,'c','Smallest tested change resolved in both directions (µV)')
    for i,(name,d)in enumerate([('Fixed','fixed'),('Balanced','balanced'),('With witness','balanced_ref')]):
        fig.text(.055,.161-.043*i,name,size=8.7,weight='bold',color=c[i])
        for j,o in enumerate(opts):
            v=[r['minimum_uV']for r in thresholds if r['design']==d and r['scenario']==o]
            txt='—'if ''in v else f'{max(map(int,v)):,}'
            x=.238+j*.111
            if i==0:fig.text(x,.207,['Fine read','Fixed step','Move step','Specimen','191 µV','Combined','All + move'][j],ha='center',size=8.2,weight='bold')
            fig.text(x,.161-.043*i,txt,ha='center',size=9,color=ink if txt!='—' else rust)
    fig.text(.052,.022,'b uses the witness design, placement 0 and both histories. Filled points are unseen. A dash means no pass through 2,000 µV.',size=8.1,color=slate)
    return save(fig,folder,'05_detection')
if __name__=='__main__':
    dest=Path(sys.argv[1]);assert not dest.exists()
    for plot in (structure,interface,section,decision,observer):plot(dest)
