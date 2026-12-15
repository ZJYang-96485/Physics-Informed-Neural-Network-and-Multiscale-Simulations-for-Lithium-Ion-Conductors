"""Recreate the four vector plates and all reported score summaries from figure data."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import ticker as mt
from matplotlib.patches import Polygon,Rectangle
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap,to_rgb
from PIL import Image,ImageDraw,ImageFont
from matplotlib import font_manager
R=Path(__file__).resolve().parents[1];D=R/'data';P=R/'figures'
P.mkdir(exist_ok=True)
navy='#142733';slate='#586974';grid='#d9e1e4';gray='#8799a4'
teal='#007969';blue='#205895';red='#b94526';gold='#efb746'
colors=[blue,red,teal]; marks=['o','^','s']
models=['input_gp','coarse','assisted']
names=['Input-only GP','Coarse FEM','FEM-assisted GP']
parts=['represented','new_geometry','high_anisotropy','combined_shift']
short=['Familiar','New shape','High anisotropy','Combined']
archs=['connected','mixed','interrupted']
ac=[teal,'#625497',red];am=['o','D','s']
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':8.1,'axes.titlesize':8.7,'axes.labelsize':8,
    'axes.edgecolor':navy,'axes.linewidth':.8,'axes.labelcolor':navy,'text.color':navy,'xtick.color':navy,'ytick.color':navy,
    'xtick.labelsize':7.2,'ytick.labelsize':7.2,'xtick.direction':'in','ytick.direction':'in',
    'xtick.major.size':3,'ytick.major.size':3,'xtick.minor.size':1.7,'ytick.minor.size':1.7,'axes.labelpad':3,
    'xtick.major.pad':3,'ytick.major.pad':3,'mathtext.fontset':'dejavusans','pdf.fonttype':42,
    'svg.fonttype':'none','svg.hashsalt':'mse404mac','legend.frameon':False,'legend.fontsize':7.4,
    'savefig.facecolor':'white','axes.unicode_minus':True})
test=pd.read_csv(D/'test_predictions.csv')
v=pd.read_csv(D/'example_voxels.csv')
bud=pd.read_csv(D/'learning_curve.csv')
gains=pd.read_csv(D/'paired_gains.csv')
def txt(f,x,y,s,fs=8.5,**kw):
    return f.text(x,y,s,fontsize=fs,ha=kw.pop('ha','left'),va=kw.pop('va','center'),**kw)
def label(f,x,y,t):txt(f,x,y,t,11,weight='bold')
def fmt(ax,minor=True):
    ax.set_axisbelow(True)
    ax.tick_params(which='both',top=True,right=True,width=.7)
    if minor:
        ax.xaxis.set_minor_locator(mt.AutoMinorLocator(2))
        ax.yaxis.set_minor_locator(mt.AutoMinorLocator(2))
def save(f,name):
    for ext in ['pdf','svg','png']:
        f.savefig(P/(name+'.'+ext),dpi=600,metadata={'Creator':'MSE 404 MAC | Computational materials research'} if ext!='png' else {})
    svg=P/(name+'.svg')
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8',newline='\n')
    plt.close(f)
def keys(f,y,labels,cc,mm,centres):
    for u,t,c,k in zip(centres,labels,cc,mm):
        f.add_artist(Line2D([u-.046,u-.002],[y,y],transform=f.transFigure,color=c,lw=1.3))
        f.add_artist(Line2D([u-.024],[y],transform=f.transFigure,color=c,marker=k,ms=4.6,mec='white',mew=.55))
        txt(f,u+.01,y,t,7.7)
def analyse():
    assert len(test)==574 and test.parent.nunique()==32 and test.id.is_unique
    assert test.groupby('parent').partition.nunique().eq(1).all()
    assert test.physical_sha256.nunique()==526 and test.groupby('physical_sha256').parent.nunique().eq(1).all()
    assert len(bud)==48 and (bud.total_worker_s<=bud.target_budget_worker_s+1e-6).all()
    byparent=test[['parent','partition']].copy()
    for m in models+['xgboost']:byparent[m]=np.log10(test[m]/test.reference).abs()
    errs=byparent.groupby(['partition','parent']).mean()
    rows=[]
    for p in parts:
        sub=test[test.partition==p]
        hit=sub.reference.between(sub.lower,sub.upper).groupby(sub.parent).all()
        for m in models+['xgboost']:
            a=errs.loc[p,m]
            diff=a-errs.loc[p,'assisted']
            lo,hi=np.quantile(np.random.default_rng(513).choice(diff.values,(5000,len(a))).mean(1),[.025,.975])
            if m in models[:2]:
                tag={'input_gp':'input_only','coarse':'Direct coarse FEM'}[m]
                g=gains[(gains.partition==p)&(gains.baseline==tag)].iloc[0]
                assert np.allclose([diff.mean(),lo,hi],[g.paired_gain,g.bootstrap_low,g.bootstrap_high],atol=1e-10)
            rows.append(dict(cohort=p,model=m,parents=len(a),responses=len(sub),parent_MAE=a.mean(),
                MAE_minus_assisted=diff.mean(),lower95=lo,upper95=hi,parents_fully_covered=int(hit.sum()) if m=='assisted' else None))
    pd.DataFrame(rows).to_csv(D/'scores.csv',index=False,float_format='%.12g')
    z=test.query("architecture!='mixed'").set_index(['partition','parent','axis','regime','architecture']).unstack()
    a,b=[z.xs(k,axis=1,level=1) for k in ['connected','interrupted']]
    out=pd.DataFrame(index=a.index)
    for m in models+['reference']:out[m]=a[m]-b[m]
    out['movement']=a.mesh_delta+b.mesh_delta
    out['identical']=a.physical_sha256.eq(b.physical_sha256)
    out['resolved']=abs(out.reference)>out.movement
    out['outcome']=np.select([out.identical,~out.resolved,out.reference.gt(0)],['identical','unresolved','connected'],default='interrupted')
    assert len(out)==192 and not out.isna().any().any()
    assert out.outcome.value_counts().to_dict()==dict(identical=48,unresolved=52,connected=73,interrupted=19)
    assert out[out.resolved].index.get_level_values('parent').nunique()==23
    for m in models:
        out[m+'_correct']=np.where(out.resolved,np.sign(out[m])==np.sign(out.reference),np.nan)
    assert out[[m+'_correct' for m in models]].sum().to_list()==[70,91,91]
    out.to_csv(D/'orientation_pairs.csv',float_format='%.12g')
    print(errs.mean().to_dict())
    print(out.groupby('axis')[[m+'_correct' for m in models]].sum())
    print('Coverage by group',[(r['cohort'],r['parents_fully_covered']) for r in rows if r['model']=='assisted'])
    return errs,out.reset_index()

cmap=LinearSegmentedColormap.from_list('projection',['#223e73','#3173a0','#3d9b9c','#95c4a0','#f8da7c','#efac34'])
def cut(ax,values,grains):
    # Orthographic projection. Visible outward normals +x, -y and +z.
    U=np.array([[.921,-.251],[.506,.437],[0.,.865]])
    keep=np.ones((9,9,9),bool);keep[:,:4,5:]=False
    lookup=lambda x: np.all((x>=0)&(x<9)) and keep[tuple(x)]
    surfaces=[]
    for pos in np.argwhere(keep):
        for side,sign,light in [(0,1,.79),(1,-1,.935),(2,1,1.)]:
            dst=pos.copy();dst[side]+=sign
            if lookup(dst):continue
            base=pos.copy();base[side]+=int(sign==1)
            i,j=np.eye(3,dtype=int)[[k for k in range(3) if k!=side]]
            poly=np.array([base,base+i,base+i+j,base+j])@U
            rgb=np.array(cmap(values[tuple(pos)]))[:3]*light
            edges=[]
            for k,d in enumerate([-j,i,j,-i]):
                if not lookup(pos+d) or lookup(dst+d) or grains[tuple(pos+d)]!=grains[tuple(pos)]:edges.append(k)
            surfaces.append((pos@np.cross(U[:,0],U[:,1]),poly,rgb,edges))
    for _,xy,rgb,edges in sorted(surfaces,key=lambda s:s[0]):
        ax.add_patch(Polygon(xy,closed=True,facecolor=rgb,edgecolor=rgb,lw=.48,joinstyle='round'))
        for k in edges:
            p,q=xy[k],xy[(k+1)%4]
            ax.plot([p[0],q[0]],[p[1],q[1]],color='white',lw=.42,solid_capstyle='round')
    ax.set(xlim=(-.2,13.1),ylim=(-3.4,12.1),aspect='equal');ax.axis('off')
    a=np.array([.5,-1.25]);b=a+4.8*U[0]
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='-|>',color=navy,lw=1.1,mutation_scale=8,shrinkA=0,shrinkB=0))
    ax.text(5.3,-2.43,r'$x$',size=8.6,va='center')
def physical():
    f=plt.figure(figsize=(6.5,4.65))
    for j,k in enumerate(archs):
        x=.017+.326*j
        label(f,x,.963,'abc'[j]);txt(f,x+.161,.961,k.title(),9,ha='center',weight='bold')
        ax=f.add_axes([x+.004,.547,.313,.395])
        cut(ax,v[k].to_numpy().reshape((9,)*3),v.grain.to_numpy().reshape((9,)*3))
    txt(f,.146,.503,r'Axial diffusivity, $D_{xx}/D_{\rm ref}$',8.1)
    bar=f.add_axes([.502,.492,.334,.024])
    bar.imshow(np.linspace(0,1,256)[None,:],extent=(0,1,0,1),aspect='auto',cmap=cmap);bar.axis('off')
    txt(f,.485,.503,'0',7.5,ha='right');txt(f,.85,.503,'1',7.5)
    keys(f,.437,[k.title() for k in archs],ac,am,[.227,.487,.691])
    label(f,.013,.385,'d');label(f,.516,.385,'e')
    ax=f.add_axes([.098,.116,.368,.25]);bx=f.add_axes([.607,.116,.371,.25])
    a=v.groupby('x')[archs].mean()
    z=test.query("parent==331100 and axis==0").set_index(['architecture','regime'])
    assert np.ptp(a.mean().values)<1e-12
    ax.axhline(a.mean().iloc[0],ls=(0,(3,2)),lw=.9,color=gray)
    for j,(k,m,c) in enumerate(zip(archs,am,ac)):
        style=dict(color=c,marker=m,ms=4.3,markeredgewidth=.48,mec='white',lw=1.3)
        ax.plot((a.index+.5)/9,a[k],**style)
        h=z.loc[k].loc[['bulk','blocking','coupled']]
        bx.errorbar(np.arange(3)+(j-1)*.07,h.reference,yerr=h.mesh_delta,capsize=2,elinewidth=1.1,**style)
    ax.set(xlim=(0,1),ylim=(0,1),xticks=[0,.25,.5,.75,1],yticks=[0,.25,.5,.75,1],xlabel=r'Position, $x/L$',ylabel=r'Section mean $D_{xx}/D_{\rm ref}$')
    bx.set(xlim=(-.33,2.33),ylim=(0,.5),xticks=[0,1,2],xticklabels=['Bulk','Blocking','Coupled'],xlabel='Interface condition',ylabel=r'Transport factor, $F_x$')
    fmt(ax);fmt(bx);bx.xaxis.set_minor_locator(mt.NullLocator())
    for t in [ax.xaxis,ax.yaxis]:t.set_major_formatter(mt.FormatStrFormatter('%.2f'))
    bx.yaxis.set_major_formatter(mt.FormatStrFormatter('%.1f'))
    save(f,'01_Grain_arrangement')


def parity(errs):
    f=plt.figure(figsize=(6.5,3.02))
    for j,(col,c,ttl) in enumerate(zip(models,colors,names)):
        x=.086+.310*j
        label(f,x-.064,.946,'abc'[j])
        txt(f,x+.134,.941,ttl,8.8,ha='center',weight='bold')
        ax=f.add_axes([x,.291,.27,.58113])
        ax.set(xscale='log',yscale='log',xlim=(.0012,2.2),ylim=(.0012,2.2),aspect='equal')
        ax.plot([.0012,2.2],[.0012,2.2],lw=.88,ls=(0,(4,2.2)),color=navy,zorder=1)
        for split,cc,size,alpha in [('other',gray,9,.57),('combined',c,12,.95)]:
            sub=test[test.partition.eq('combined_shift')==(split=='combined')]
            ax.scatter(sub.reference,sub[col],s=size,facecolor=cc,edgecolor='white',lw=.3,alpha=alpha,zorder=2)
        fmt(ax,False)
        for axis in [ax.xaxis,ax.yaxis]:
            axis.set_major_locator(mt.FixedLocator([.01,.1,1]))
            axis.set_major_formatter(mt.FixedFormatter(['0.01','0.1','1']))
            axis.set_minor_locator(mt.LogLocator(base=10,subs=np.arange(2,10),numticks=12))
            axis.set_minor_formatter(mt.NullFormatter())
        if j:ax.tick_params(labelleft=False)
        else:ax.set_ylabel(r'Predicted $F$')
        if j==1:ax.set_xlabel(r'Reference $F$ from higher-order FEM',labelpad=4.3)
        ax.text(.943,.071,format(errs[col].mean(),'.4f'),transform=ax.transAxes,ha='right',size=9.4,color=c,weight='bold')
        ax.text(.943,.187,'MAE (dex)',transform=ax.transAxes,ha='right',size=7.2,color=slate)
    for x,c in zip([.139,.154,.169],colors):
        f.add_artist(Line2D([x],[.059],transform=f.transFigure,color=c,marker='o',mew=0,ms=4.2))
    txt(f,.186,.059,'Combined test',7.5)
    f.add_artist(Line2D([.435],[.059],transform=f.transFigure,color=gray,marker='o',mew=0,ms=4.2))
    txt(f,.452,.059,'Other tests',7.5)
    f.add_artist(Line2D([.66,.71],[.059,.059],transform=f.transFigure,color=navy,dashes=[4,2.2],lw=.88))
    txt(f,.725,.059,'Ideal prediction',7.5)
    save(f,'02_Transport_prediction')

def benefit(errs):
    f=plt.figure(figsize=(6.5,3.26))
    label(f,.013,.947,'a');label(f,.512,.947,'b')
    txt(f,.248,.944,'Training budget',9,ha='center',weight='bold')
    txt(f,.77,.944,'Benefit of FEM assistance',8.65,ha='center',weight='bold')
    ax=f.add_axes([.092,.194,.357,.65]);bx=f.add_axes([.706,.194,.265,.65])
    h=bud.pivot_table(index='requested_parent_budget',columns='model',values='MAE')
    ax.set_yscale('log')
    ax.axhline(errs.coarse.mean(),color=red,lw=1.25,dashes=[4,2.3])
    xx=np.array([8,16,32,48])
    for j,(key,c,mark) in enumerate([('input_only',blue,'o'),('coarse_assisted',teal,'s')]):
        a=bud[bud.model==key].pivot(index='requested_parent_budget',columns='seed',values='MAE')
        ax.plot(xx,a.mean(axis=1),color=c,marker=mark,ms=5,mec='white',mew=.55,lw=1.6,zorder=4)
        for v0,(a0,h0) in enumerate(a.iterrows()):
            ax.scatter(np.full(len(h0),xx[v0])+np.linspace(-.95,.95,len(h0)),h0,s=8,color=c,alpha=.59,lw=.2,edgecolors='white',zorder=2)
    ax.set(xticks=xx,xticklabels=['8','16','32','48'],xlim=(4,52),ylim=(.012,.25),xlabel='Nominal training budget\n(geometries)',ylabel='Test MAE (dex)')
    ax.yaxis.set_major_locator(mt.FixedLocator([.015,.025,.05,.1,.2]))
    ax.yaxis.set_major_formatter(mt.FixedFormatter(['0.015','0.025','0.050','0.100','0.200']))
    ax.yaxis.set_minor_formatter(mt.NullFormatter())
    ax.text(48,.205,'Input-only GP',ha='right',va='center',color=blue,weight='bold',fontsize=7.6)
    ax.text(48,.047,'Coarse FEM',ha='right',va='center',color=red,weight='bold',fontsize=7.6)
    ax.text(48,.032,'FEM-assisted GP',ha='right',va='center',color=teal,weight='bold',fontsize=7.6)
    fmt(ax,False)
    for j,(base,c,m) in enumerate([('input_only',blue,'o'),('Direct coarse FEM',red,'^')]):
        v1=gains[gains.baseline==base].set_index('partition').loc[parts]
        y=np.arange(4)+.145*(2*j-1)
        a=v1.paired_gain.to_numpy()
        bx.errorbar(a,y,xerr=[a-v1.bootstrap_low,v1.bootstrap_high-a],linestyle='none',capsize=2,fmt=m,
            ms=5,mew=.75,lw=1.25,color=c,mfc=c,ecolor=c)
    bx.set(xlim=(-.012,.3),ylim=(3.52,-.52),xticks=[0,.1,.2,.3],yticks=np.arange(4),yticklabels=short,
           xlabel='Decrease in MAE (dex)')
    bx.xaxis.set_major_formatter(mt.FormatStrFormatter('%.1f'))
    bx.axvline(0,color=gray,lw=.75,dashes=[3,2],zorder=0)
    for i in range(3):bx.axhline(.5+i,color=grid,lw=.52,zorder=0)
    bx.tick_params(axis='y',length=0,pad=4)
    bx.xaxis.set_minor_locator(mt.AutoMinorLocator(2));bx.tick_params(axis='x',which='both',top=True)
    handles=[Line2D([],[],marker=m,color=c,lw=1.1,ms=4.5) for c,m in zip(colors,marks)]
    bx.legend(handles,['vs input-only GP','vs coarse FEM'],loc='upper right',borderaxespad=.3,handlelength=1.25,handletextpad=.45,fontsize=6.9)
    save(f,'03_Generalization')

def decision(z):
    f=plt.figure(figsize=(6.5,4.95))
    # Each cell is a connected/interrupted contrast with all other conditions fixed.
    dc={'connected':teal,'interrupted':'#ce652e','unresolved':'#bac9d1','identical':'#eef2f4'}
    label(f,.016,.964,'a')
    for j,(part,title) in enumerate(zip(parts,short)):
        x=.111+j*.222
        txt(f,x+.083,.963,title,8.25,weight='bold',ha='center')
        ax=f.add_axes([x,.545,.166,.30])
        sub=z[z.partition==part];base=int(sub.parent.min())
        for r in sub.itertuples():
            y=r.parent-base
            start=r.axis*3.33
            k=start+['bulk','blocking','coupled'].index(r.regime)
            ax.add_patch(Rectangle((k,y),1,1,facecolor=dc[r.outcome],edgecolor='white',lw=.95))
            if r.identical:ax.text(k+.5,y+.51,'=',size=6.8,color=slate,ha='center',va='center')
            if r.resolved and r.assisted_correct==0:
                ax.plot(k+.5,y+.5,'x',c='white',ms=5,mew=1.25)
        for pos,t in [(1.5,'$x$'),(4.83,'$y$')]:
            ax.text(pos,-1.37,t,va='center',ha='center',fontsize=8.1)
            ax.plot([pos-1.47,pos+1.47],[-.99,-.99],color=navy,clip_on=False,lw=.6)
        for start in [0,3.33]:
            for k,t in enumerate('BRS'):ax.text(start+k+.5,-.48,t,va='center',ha='center',size=6.8,color=slate)
        ax.set(xlim=(0,6.33),ylim=(8,0));ax.axis('off')
        if j==0:
            for k in range(8):ax.text(-.4,k+.52,str(k+1),ha='right',va='center',size=7)
            txt(f,.037,.697,'Geometry index',8,ha='center',rotation=90)
    for x,k,t in zip([.035,.224,.425,.602,.764],list(dc)+['miss'],['Connected','Interrupted','Near tie','Identical','Assisted GP miss']):
        f.add_artist(Rectangle((x,.484),.021,.027,transform=f.transFigure,fc=dc.get(k,teal),ec='#cbd2d5' if k=='identical' else 'none',lw=.45))
        if k=='identical':txt(f,x+.0105,.497,'=',7,color=slate,ha='center')
        if k=='miss':txt(f,x+.0105,.497,'×',8,weight='bold',color='white',ha='center')
        txt(f,x+.029,.497,t,7.2)
    label(f,.016,.409,'b');label(f,.523,.409,'c')
    txt(f,.266,.408,'Resolved comparisons',8.55,weight='bold',ha='center')
    txt(f,.777,.408,'One ranking reversal',8.55,weight='bold',ha='center')
    ax=f.add_axes([.094,.105,.373,.251]);bx=f.add_axes([.621,.105,.345,.251])
    for j,(model,c,m) in enumerate(zip(models,colors,marks)):
        a=z[z.resolved].groupby('axis')[model+'_correct'].agg(['count','sum'])
        vals=100*a['sum']/a['count']
        ax.plot(np.array([0,1])+.14*(j-1),vals,marker=m,ms=5.3,mec='white',mew=.55,ls='none',color=c)
    ax.set(xlim=(-.43,1.43),ylim=(55,105),xticks=[0,1],yticks=[60,70,80,90,100],xticklabels=[r'$x$  (63 pairs)',r'$y$  (29 pairs)'],ylabel='Correct rankings (%)',xlabel='Drive direction')
    ax.grid(axis='y',color=grid,lw=.53);fmt(ax,False)
    ax.legend([Line2D([],[],marker=m,color=c,ms=4.7,ls='none') for m,c in zip(marks,colors)],names,loc='lower left',frameon=True,edgecolor='none',facecolor='white',framealpha=1,handletextpad=.3,handlelength=.9,labelspacing=.3,borderaxespad=.35,fontsize=6.9)
    s=test.query("parent==332106 and axis==1 and regime=='blocking'").set_index('architecture').loc[['connected','interrupted']]
    for k,c,m,name,xoff in [('reference',navy,'D','Reference',0),('coarse',red,'^','Coarse FEM',0),('assisted',teal,'s','Assisted GP',0)]:
        a=s[k].values
        bx.plot([0,1],a,marker=m,color=c,ms=5.2,mec='white',mew=.5,lw=1.35)
        bx.text(.5,a.mean()+.0019,name,size=7.0,color=c,ha='center',va='bottom',weight='bold')
    bx.set(xlim=(-.36,1.36),ylim=(.059,.103),xticks=[0,1],xticklabels=['Connected','Interrupted'],yticks=[.06,.07,.08,.09,.10],ylabel=r'Transport factor, $F_y$',xlabel='Orientation arrangement')
    fmt(bx,False);bx.yaxis.set_major_formatter(mt.FormatStrFormatter('%.2f'))
    save(f,'04_Design_decisions')

def sheet():
    a=Image.new('RGB',(2170,1630),'white');draw=ImageDraw.Draw(a)
    ft=ImageFont.truetype(font_manager.findfont(font_manager.FontProperties(family='DejaVu Sans',weight='bold')),28)
    for k,p in enumerate(sorted(P.glob('0?_*.png'))):
        im=Image.open(p).convert('RGB');im.thumbnail((1000,717),Image.Resampling.LANCZOS)
        x=1080*(k%2)+20;y=806*(k//2)+10
        draw.text((x+25,y+10),['01   Grain arrangement','02   Predicting transport','03   Generalization','04   Ranking microstructures'][k],fill=navy,font=ft)
        a.paste(im,(x+(1030-im.width)//2,y+57+(724-im.height)//2))
    a.save(P/'Contact_sheet.png',dpi=(300,300))
if __name__=='__main__':
    errs,z=analyse()
    physical();parity(errs);benefit(errs);decision(z);sheet()
