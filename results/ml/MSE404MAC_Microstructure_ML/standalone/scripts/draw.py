"""Offline Matplotlib plates. Run after the parent directory is available."""
from pathlib import Path
from itertools import product
import json
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import ticker as mt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[1]
D=R/'data'; S=R.parent/'data'; P=R/'figures'
P.mkdir(exist_ok=True)
c='#181d20';red='#cc2526';blue='#23588a';teal='#007974';gray='#8295a3'
arch=['connected','mixed','interrupted']
test=pd.read_csv(S/'test_predictions.csv')
vox=pd.read_csv(S/'example_voxels.csv')
audit=json.loads((D/'audit.json').read_text())
lab=['Grain arrangement','Finite elements','Concentration and flux','Interface transport',
     'Error correction','Prediction accuracy','Training budget','Unfamiliar structures','Design ranking']
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],
     'mathtext.fontset':'dejavusans','font.size':11.8,'font.weight':'bold','axes.labelsize':13,
     'axes.edgecolor':c,'axes.linewidth':2.25,'axes.labelweight':'bold','axes.labelcolor':c,'text.color':c,
     'xtick.color':c,'ytick.color':c,'xtick.direction':'in','ytick.direction':'in','xtick.minor.visible':True,
     'ytick.minor.visible':True,'xtick.major.width':1.85,'ytick.major.width':1.85,'xtick.minor.width':1.25,
     'ytick.minor.width':1.25,'xtick.major.size':8,'ytick.major.size':8,'xtick.minor.size':4,'ytick.minor.size':4,
     'xtick.top':True,'ytick.right':True,'axes.labelpad':7,'xtick.major.pad':5,'ytick.major.pad':5,
     'svg.fonttype':'none','svg.hashsalt':'404-standalone','pdf.fonttype':42,'savefig.facecolor':'white',
     'legend.frameon':False,'legend.fontsize':11.4,'legend.handlelength':2,'legend.handletextpad':.7})
def txt(f,x,y,s,sz=11.5,**kw):
    return f.text(x,y,s,fontsize=sz,ha=kw.pop('ha','center'),va='center',**kw)
def sq():
    f=plt.figure(figsize=(6.5,6.34))
    ax=f.add_axes([.143,.127,.821,.821*6.5/6.34])
    for a in (ax.xaxis,ax.yaxis):a.set_minor_locator(mt.AutoMinorLocator(4))
    return f,ax
def save(f,n):
    key=f'{n:02d}_'+lab[n-1].replace(' ','_')
    f.canvas.draw();r=f.canvas.get_renderer()
    for t in f.findobj(mpl.text.Text):
        if t.get_visible() and t.get_text() and t.get_transform() is not None:
            bb=t.get_window_extent(r)
            if bb.width>0 and (bb.x0<0 or bb.y0<0 or bb.x1>f.bbox.x1 or bb.y1>f.bbox.y1):
                print('Check text',key,t.get_text(),bb.bounds)
    for ext in ['pdf','svg','png']:
        meta={'Creator':'MSE 404 MAC'} if ext!='png' else {}
        if ext=='pdf':meta['CreationDate']=None
        if ext=='svg':meta['Date']=None
        f.savefig(P/(key+'.'+ext),dpi=600,metadata=meta)
    file=P/(key+'.svg')
    file.write_text('\n'.join(line.rstrip() for line in file.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8',newline='\n')
    plt.close(f)
def bar(f,ax,cmap,title,y):
    cb=mpl.colorbar.ColorbarBase(ax,cmap=cmap,norm=mpl.colors.Normalize(0,1),orientation='horizontal',
                               ticks=np.arange(0,1.01,.2),format='%.1f')
    cb.ax.tick_params(which='both',top=False,right=False,length=3,width=1,labelsize=9.7,pad=3)
    cb.ax.minorticks_off();cb.outline.set_linewidth(.8)
    if cb.solids is not None:
        cb.solids.set_rasterized(False);cb.solids.set_edgecolor('face');cb.solids.set_linewidth(.72)
    txt(f,.5,y,title,10.7)
def letter(f,x,y,k):
    txt(f,x,y,'abc'[k],14,ha='left')
def tag(f,x,y,t):
    txt(f,x,y,t,11.4)
proj=LinearSegmentedColormap.from_list('diffusion',['#1b386c','#2675a5','#339493','#9bc6a4','#f7da87','#f2ae30'])
U=np.array([[.92,-.255],[.51,.435],[0.,.87]])
def cut(ax,values,grains):
    # Display-only cut through the +z, -y edge. Solutions use the complete cube.
    keep=np.ones((9,9,9),bool);keep[:,:4,5:]=False
    inside=lambda v: np.all((v>=0)&(v<9)) and keep[tuple(v)]
    faces=[]
    for pos in np.argwhere(keep):
        for side,sign,light in [(0,1,.77),(1,-1,.925),(2,1,1.)]:
            dst=pos.copy();dst[side]+=sign
            if inside(dst):continue
            base=pos.copy();base[side]+=int(sign==1)
            i,j=np.eye(3,dtype=int)[[k for k in range(3) if k!=side]]
            poly=np.array([base,base+i,base+i+j,base+j])@U
            rgb=np.array(proj(values[tuple(pos)]))[:3]*light
            edges=[k for k,d in enumerate([-j,i,j,-i]) if not inside(pos+d) or inside(dst+d) or grains[tuple(pos+d)]!=grains[tuple(pos)]]
            faces.append((pos@np.cross(U[:,0],U[:,1]),poly,rgb,edges))
    for _,xy,rgb,edges in sorted(faces,key=lambda x:x[0]):
        ax.add_patch(Polygon(xy,closed=True,facecolor=rgb,edgecolor=rgb,lw=.43,joinstyle='round'))
        for k in edges:
            p,q=xy[k],xy[(k+1)%4]
            ax.plot([p[0],q[0]],[p[1],q[1]],color='white',lw=.58,solid_capstyle='round')
    ax.set(xlim=(-.2,13.07),ylim=(-3.5,12.2),aspect='equal');ax.axis('off')
    a=np.array([.6,-1.44]);b=a+5*U[0]
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='-|>',color=c,lw=1.5,mutation_scale=9,shrinkA=0,shrinkB=0))
    ax.text(5.65,-2.76,r'$x$',size=11.6,va='center')
def grains():
    f=plt.figure(figsize=(6.5,3.72))
    assert np.ptp(vox[arch].mean())<1e-12
    for i,t in enumerate(arch):
        x=.173+.327*i
        letter(f,x-.151,.939,i);tag(f,x+.012,.935,t.capitalize())
        cut(f.add_axes([x-.15,.351,.30,.538]),vox[t].to_numpy().reshape((9,)*3),vox.grain.to_numpy().reshape((9,)*3))
        val=test.query("parent==331100 and axis==0 and architecture==@t and regime=='bulk'").reference.item()
        txt(f,x,.292,r'$F_x$ = '+format(val,'.3f'),11)
    bar(f,f.add_axes([.19,.105,.62,.038]),proj,r'Axial diffusivity, $D_{xx}/D_{\mathrm{ref}}$',.2)
    save(f,1)
def elements():
    f=plt.figure(figsize=(6.5,3.37))
    data=pd.read_csv(D/'fem_levels.csv').query("architecture=='interrupted' and regime=='bulk'")
    for j,p in enumerate([1,2,3]):
        x=.173+.327*j
        letter(f,x-.151,.935,j)
        tag(f,x+.011,.93,['Trilinear','Triquadratic','Tricubic'][j])
        a=f.add_axes([x-.149,.308,.298,.558])
        u=np.array([[.98,-.206],[.44,.39],[0.,.978]])
        a.set(xlim=(-.08,1.5),ylim=(-.29,1.452),aspect='equal')
        a.axis('off')
        pts=np.array(list(product(range(p+1),repeat=3)))
        xy=pts@u/p
        for i,t in enumerate(pts):
            for k in range(3):
                if t[k]==p:continue
                endpoints=xy[[i,i+(p+1)**(2-k)]]
                w=np.delete(t,k)
                edge=np.all((w==0)|(w==p))
                visible=any(t[m]==[p,0,p][m] for m in range(3) if m!=k)
                a.plot(*endpoints.T,color=c if edge and visible else ('#7891a0' if visible else '#b5c4cd'),
                       lw=1.35 if edge else .75,ls='-' if visible else (0,(2,1.5)))
        interior=((pts>0)&(pts<p)).all(axis=1)
        for sel,col in [(~interior,blue),(interior,red)]:
            a.scatter(*xy[sel].T,s=29 if p<3 else 22,fc=col,ec='white',lw=.7,zorder=4)
        row=data.query('order==@p').iloc[0]
        txt(f,x,.251,rf'$Q_{p}$   '+str((p+1)**3)+' nodes',11.3)
        txt(f,x,.154,f'{row.dofs:,} global DOFs',10,color='#415562')
        txt(f,x,.060,r'$F_x$ = '+f'{row.F:.5f}',11.1)
    save(f,2)
def basis(s):
    from numpy.polynomial import Polynomial
    v=np.arange(4)/3
    a=[Polynomial.fromroots(np.delete(v,i)) for i in range(4)]
    return tuple(np.array([f(s)/f(v[i]) if j==0 else f.deriv()(s)/f(v[i]) for i,f in enumerate(a)]).T for j in [0,1])
def section(name,steps=14):
    z=np.load(D/(name+'_plane.npz'))
    B,_=basis(np.linspace(0,1,steps+1))
    b,g=basis(.5)
    u=z['coeff']
    field=np.einsum('ai,bj,k,nijk->nab',B,B,b,u,optimize=True)
    grad=9*np.stack([np.einsum('i,j,k,nijk->n',*l,u) for l in [(g,b,b),(b,g,b),(b,b,g)]],axis=1)
    flux=-np.einsum('nij,nj->ni',z['K'][z['labels']],grad)
    C=np.full((9*steps+1,)*2,np.nan)
    for coords,val in zip(z['cells'],field):
        x,y=coords[:2]*steps
        part=C[x:x+steps+1,y:y+steps+1]
        assert np.nanmax(np.abs(part-val),initial=0)<1e-10
        part[:]=val
    assert np.isfinite(C).all() and np.allclose(C[0],0) and np.allclose(C[-1],1)
    assert np.array_equal(z['labels'],vox.query("z==4").grain.to_numpy())
    return C.T,(z['cells'][:,:2]+.5)/9,flux[:,:2]
def fields():
    f=plt.figure(figsize=(6.5,4.6))
    cm=LinearSegmentedColormap.from_list('chemical',['#213365','#246996','#429baf','#aed8c5','#ffe5a0','#f49349','#b73937'])
    for i,t in enumerate(['connected','interrupted']):
        l=.093+.484*i
        a=f.add_axes([l,.3,.391,.391*6.5/4.6])
        letter(f,l-.065,.932,i);tag(f,l+.195,.928,t.capitalize())
        C,p,v=section(t)
        xy=np.linspace(0,1,len(C))
        print(t,'plane range',C.min(),C.max())
        assert C.min()>-1e-7 and C.max()<1.0000001
        cf=a.contourf(xy,xy,np.clip(C,0,1),levels=np.linspace(0,1,65),cmap=cm)
        cf.set_edgecolor('face');cf.set_linewidth(.3)
        a.contour(xy,xy,C,levels=np.arange(.1,1,.1),colors='white',linewidths=.6,alpha=.86)
        vv=v/np.linalg.norm(v,axis=1,keepdims=True)
        a.quiver(*p.T,*vv.T,color=c,pivot='mid',angles='xy',units='xy',scale_units='xy',scale=14,width=.0077,
                 headwidth=4,headlength=4.3,headaxislength=4.1,edgecolors='white',linewidth=.22)
        a.set(xlim=(0,1),ylim=(0,1),xticks=[0,.5,1],yticks=[0,.5,1],aspect='equal')
        a.set_xlabel(r'$x/L$',size=11,labelpad=2)
        a.set_ylabel(r'$y/L$',size=11,labelpad=1)
        a.tick_params(labelsize=9,length=5,width=1.35,pad=3)
        for side in a.spines.values():side.set_linewidth(1.55)
        for k in (a.xaxis,a.yaxis):
            k.set_minor_locator(mt.AutoMinorLocator(5));k.set_major_formatter(mt.FormatStrFormatter('%.1f'))
        a.tick_params(which='minor',length=2.5,width=.85)
    bar(f,f.add_axes([.204,.08,.592,.028]),cm,r'Normalized concentration, $c$',.155)
    save(f,3)
def interface():
    f,a=sq()
    dat=test.query('parent==331100 and axis==0')
    for k,(col,mark) in enumerate([(blue,'o'),(teal,'s'),(red,'^')]):
        d=dat[dat.architecture==arch[k]].set_index('regime').loc[['bulk','blocking','coupled']]
        a.errorbar(range(3),d.reference,yerr=d.mesh_delta,color=col,marker=mark,lw=2,ms=8.2,mec=col,
                   mfc='white',mew=1.7,capsize=4,elinewidth=1.4,label=arch[k].capitalize(),zorder=4)
    a.set(xlim=(-.24,2.24),ylim=(0,.6),xticks=[0,1,2],xticklabels=['Perfect\ncontact','Normal\nresistance','Resistance\n+ sheet'],yticks=np.arange(0,.61,.1),
          ylabel=r'Transport factor, $F_x$ (dimensionless)')
    a.xaxis.set_minor_locator(mt.NullLocator())
    a.legend(loc='upper center',ncol=3,fontsize=10.7,columnspacing=1.12,handlelength=1.8,handletextpad=.5,borderaxespad=1.35)
    save(f,4)


def stages():
    f,a=sq()
    step=pd.read_csv(D/'corrections.csv').set_index('id')
    t=test.set_index('id').loc[step.index]
    y=np.log10(step[['coarse','scaled','assisted']].div(t.reference,axis=0)).abs().groupby(t.parent).mean().to_numpy()
    assert y.shape==(32,3) and np.isclose(y[:,2].mean(),audit['mae']['assisted'])
    rng=np.random.default_rng(audit['seed'])
    boot=y[rng.integers(0,len(y),(10000,len(y)))].mean(axis=1)
    lo,hi=np.quantile(boot,[.025,.975],axis=0)
    m=y.mean(axis=0)
    a.set_yscale('log')
    for v in y:
        a.plot(np.arange(3),v,color='#bac5cc',lw=.9,marker='o',ms=4,mfc='white',mec='#728691',mew=.75)
    a.errorbar(np.arange(3),m,yerr=[m-lo,hi-m],color=red,lw=2.1,capsize=6,elinewidth=1.7,
               marker='o',ms=8.5,mec=c,mfc='white',mew=1.6,zorder=10)
    a.set(xlim=(-.3,2.3),ylim=(.002,.85),xticks=[0,1,2],xticklabels=['Coarse FEM','Scaled mean','Assisted GP'],
          ylabel=r'MAE of $\log_{10} F$ (dex)')
    a.xaxis.set_minor_locator(mt.NullLocator())
    a.set_yticks([.003,.01,.03,.1,.3],['0.003','0.01','0.03','0.1','0.3'])
    a.yaxis.set_minor_locator(mt.LogLocator(base=10,subs=range(2,10)))
    a.yaxis.set_minor_formatter(mt.NullFormatter())
    a.legend([Line2D([],[],color=red,lw=2,marker='o',ms=7,mfc='white',mec=c,mew=1.3),
              Line2D([],[],color='#adbcc5',marker='o',mfc='white',mec='#728691',ms=5,lw=1.15)],
             ['Mean and 95% interval','Individual geometry'],loc='upper right',borderaxespad=1.1)
    save(f,5)
def parity():
    f,a=sq()
    y=test.assisted;x=test.reference
    mae=np.log10(y/x).abs().groupby(test.parent).mean().mean()
    assert len(test)==574 and test.parent.nunique()==32 and max(x.max(),y.max())<1.4
    a.plot([0,1.4],[0,1.4],color=red,lw=2.25,label='1:1 agreement')
    a.scatter(x,y,facecolor='white',edgecolor=c,s=23,lw=1.12,zorder=4,label='GP predictions')
    ticks=np.arange(0,1.41,.2)
    a.set(xlim=(0,1.4),ylim=(0,1.4),xticks=ticks,yticks=ticks,
          xlabel=r'Finite-element transport, $F_{\mathrm{FE}}$ (dimensionless)',
          ylabel=r'Predicted transport, $F_{\mathrm{GP}}$ (dimensionless)')
    for ax in [a.xaxis,a.yaxis]:ax.set_major_formatter(mt.FormatStrFormatter('%.1f'))
    a.legend(loc='upper left',borderaxespad=1.15,markerscale=1.46)
    a.text(.948,.067,r'MAE ($\log_{10} F$) = '+f'{mae:.4f}',size=12.3,ha='right',transform=a.transAxes)
    save(f,6)
def budget():
    f,a=sq()
    b=pd.read_csv(S/'learning_curve.csv')
    assert (b.total_worker_s<=b.target_budget_worker_s+1.e-5).all()
    a.set_yscale('log')
    for m,k,col,shape in [('input_only','Input-only GP',c,'o'),('coarse_assisted','FEM-assisted GP',teal,'s')]:
        t=b.query('model==@m').groupby('requested_parent_budget').MAE
        y=t.mean()
        assert t.size().eq(6).all()
        a.errorbar(y.index,y,yerr=[y-t.min(),t.max()-y],color=col,marker=shape,ms=7.8,mfc='white',mec=col,mew=1.6,lw=2,
            capsize=5,elinewidth=1.6,label=k)
    a.axhline(audit['mae']['coarse'],ls=(0,(5,3)),color=red,lw=2,label='Coarse FEM')
    a.set(xlim=(4,52),ylim=(.012,.41),xticks=[8,16,24,32,40,48],
          xlabel='Nominal training budget (geometries)',ylabel=r'Test MAE of $\log_{10} F$ (dex)')
    a.yaxis.set_minor_locator(mt.LogLocator(base=10,subs=range(2,10)))
    a.yaxis.set_minor_formatter(mt.NullFormatter())
    a.set_yticks([.015,.02,.03,.05,.1,.2,.3],['0.015','0.02','0.03','0.05','0.10','0.20','0.30'])
    a.legend(loc='upper right',borderaxespad=1.04)
    save(f,7)
def gains():
    f,a=sq()
    t=pd.read_csv(S/'paired_gains.csv')
    a.axvline(0,lw=1.35,ls=(0,(4,3)),color=gray)
    for m,k,dy,col,mark in [('input_only','vs. input-only GP',.135,c,'o'),('Direct coarse FEM','vs. coarse FEM',-.135,red,'s')]:
        v=t[t.baseline==m].set_index('partition').loc[['represented','new_geometry','high_anisotropy','combined_shift']]
        x=v.paired_gain
        a.errorbar(x,np.arange(3,-1,-1)+dy,xerr=[x-v.bootstrap_low,v.bootstrap_high-x],ls='none',
                   elinewidth=1.7,capsize=5,color=col,marker=mark,mfc='white',ms=8,mew=1.55,label=k)
    a.set(xlim=(-.012,.30),ylim=(-.52,3.55),xticks=np.arange(0,.31,.05),
          yticks=[3,2,1,0],yticklabels=['Familiar','New void\npatterns','Higher\nanisotropy','Combined\nchanges'],
          xlabel='Reduction in MAE with the assisted GP (dex)')
    a.tick_params(axis='y',labelsize=11,pad=8)
    a.xaxis.set_major_formatter(mt.FormatStrFormatter('%.2f'))
    a.set_position([.218,.132,.75,.75*6.5/6.34])
    a.yaxis.set_minor_locator(mt.NullLocator())
    a.legend(loc='upper right',borderaxespad=1.35)
    save(f,8)
def ranking():
    f,a=sq()
    z=pd.read_csv(S/'orientation_pairs.csv').query('resolved')
    x=z.reference;y=z.assisted
    assert len(z)==92 and z.parent.nunique()==23 and z.assisted_correct.sum()==91
    err=(x*y<0)
    assert err.sum()==1
    def plot(ax,limits,sub=False):
        ax.axhline(0,color=gray,lw=.95,ls=(0,(3,2)))
        ax.axvline(0,ymax=1 if sub else .535,color=gray,lw=.95,ls=(0,(3,2)))
        ax.plot(limits,limits,color=red,lw=1.45 if sub else 2.1,label='1:1 agreement')
        ax.scatter(x[~err],y[~err],s=18 if sub else 29,ec=c,fc='white',lw=1 if sub else 1.18,zorder=3,label='Correct order')
        ax.scatter(x[err],y[err],s=48 if sub else 56,color=red,marker='x',lw=2.1,zorder=4,label='Reversed order')
        ax.set(xlim=limits,ylim=limits)
    plot(a,(-.10,.40))
    a.set(xticks=np.arange(-.1,.41,.1),yticks=np.arange(-.1,.41,.1),
          xlabel=r'Finite-element contrast, $\Delta F_{\mathrm{FE}}$ (dimensionless)',
          ylabel=r'Predicted contrast, $\Delta F_{\mathrm{GP}}$ (dimensionless)')
    a.legend(loc='lower right',borderaxespad=1.35,fontsize=11)
    sub=a.inset_axes([.191,.595,.35,.35])
    plot(sub,(-.0064,.0064),True)
    for ax in [sub.xaxis,sub.yaxis]:
        ax.set_ticks([-.005,0,.005])
        ax.set_major_formatter(mt.FormatStrFormatter('%.3f'))
        ax.set_minor_locator(mt.AutoMinorLocator(5))
    sub.tick_params(which='major',labelsize=8.75,length=4.5,width=1.2,pad=3)
    sub.tick_params(which='minor',length=2.2,width=.9)
    for sp in sub.spines.values():sp.set_linewidth(1.5)
    save(f,9)
def contact():
    W=2910;H=2930
    out=Image.new('RGB',(W,H),'white')
    draw=ImageDraw.Draw(out)
    font=ImageFont.truetype(font_manager.findfont(font_manager.FontProperties(weight='bold')),35)
    for i,p in enumerate(sorted(P.glob('0?_*.png'))):
        x=970*(i%3);y=[12,861,1894][i//3]
        draw.text((x+35,y+6),f'{i+1:02d}   {lab[i]}',font=font,fill=c)
        im=Image.open(p).convert('RGB')
        im.thumbnail((919,733 if i<3 else 911),Image.Resampling.LANCZOS)
        out.paste(im,(x+(970-im.width)//2,y+85+((733 if i<3 else 911)-im.height)//2))
    out.save(R/'Preview.png',dpi=(300,300))
def run():
    grains();elements();fields();interface();stages();parity();budget();gains();ranking();contact()
if __name__=='__main__':run()
