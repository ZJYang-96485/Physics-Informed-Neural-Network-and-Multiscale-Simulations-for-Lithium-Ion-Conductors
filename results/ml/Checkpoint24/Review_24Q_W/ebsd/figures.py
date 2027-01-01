"""Create the four figure plates from packaged tables and sparse slices."""
from sources import HERE,Z,save
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,AsinhNorm,TwoSlopeNorm
from matplotlib.collections import LineCollection,PolyCollection
from matplotlib.lines import Line2D
from matplotlib.backends.backend_pdf import PdfPages
from pathlib import Path
import argparse,io
from verify import rows
from bridge import C
from texture import reconstruct
NAVY='#122D40'
MUTE='#485F6C'
PALE='#D4DEE3'
BLUE='#176485'
TEAL='#008379'
RUST='#B74225'
GOLD='#CC8218'
GREY='#798C97'
GRAIN=[TEAL,'#E4A33A','#8377A8']
mpl.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','text.color':NAVY,
    'axes.labelcolor':NAVY,'xtick.color':MUTE,'ytick.color':MUTE,'axes.edgecolor':GREY,
    'axes.linewidth':.6,'xtick.labelsize':8,'ytick.labelsize':8,'pdf.fonttype':42,
    'axes.spines.top':False,'axes.spines.right':False,'lines.solid_capstyle':'round'})
def txt(f,x,y,s,n=9,c=NAVY,b=False,**kwargs):
    return f.text(x,y,s,fontsize=n,color=c,weight='bold' if b else 'normal',**kwargs)
def line(f,x0,y,x1,c=PALE):
    f.add_artist(Line2D([x0,x1],[y,y],color=c,lw=.8,transform=f.transFigure))
def plate(number,title,sub):
    f=plt.figure(figsize=(11.8,8.2))
    txt(f,.045,.951,'NMC811     /     SITE 5     /     EXPERIMENTAL ORIENTATIONS',9,TEAL,True)
    txt(f,.955,.951,'24Q     /     '+number,9,MUTE,True,ha='right')
    txt(f,.045,.899,title,19,b=True)
    txt(f,.045,.861,sub,10,MUTE)
    line(f,.045,.836,.955)
    line(f,.045,.061,.955)
    txt(f,.045,.029,'Source   Gott et al.   •   Battery Imaging Library   •   Site 5 EBSD   •   doi.org/10.5281/zenodo.18037709',8,MUTE)
    txt(f,.955,.029,'One measured 2D section    /    Simulated response',8,MUTE,ha='right')
    return f
def panel(f,x,y,s):
    txt(f,x,y,s,10.5,b=True)
def boundary(ax,g,L):
    h=L/len(g)
    seg=[]
    for i,j in np.argwhere(np.diff(g,axis=0)!=0):
        seg.append([((i+1)*h,j*h),((i+1)*h,(j+1)*h)])
    for i,j in np.argwhere(np.diff(g,axis=1)!=0):
        seg.append([(i*h,(j+1)*h),((i+1)*h,(j+1)*h)])
    ax.add_collection(LineCollection(seg,colors=NAVY,linewidths=.8))
def map2(f,x,y,w,p,values,norm,cmap,labels=True,port='right'):
    g=p['grain']
    L=len(g)*.05
    ax=f.add_axes([x,y,w,w*11.8/8.2])
    image=ax.imshow(values.T,origin='lower',extent=[0,L,0,L],norm=norm,cmap=cmap,interpolation='none')
    boundary(ax,g,L)
    ax.set_xlim(0,L)
    ax.set_ylim(0,L)
    ax.set_xticks([0,L/2,L])
    ax.set_yticks([0,L/2,L])
    ax.tick_params(length=2,pad=2)
    if labels:
        ax.set_xlabel('x (µm)',labelpad=2)
        ax.set_ylabel('y (µm)',labelpad=1)
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(True)
    if port:
        ax.spines[port].set_color(RUST)
        ax.spines[port].set_linewidth(2.6)
    return ax,image
def grainmap(f,x,y,w,p,labels=True):
    g=p['grain']
    a=np.searchsorted(p['labels'],g)
    ax,_=map2(f,x,y,w,p,a,mpl.colors.Normalize(0,2),ListedColormap(GRAIN),labels,port=None)
    width=len(g)*.05
    for i,R in enumerate(p['ordered']):
        cx,cy=(np.argwhere(a==i).mean(0)+.5)*.05
        v=R[:2,2]*width*.135
        l=np.array([[cx,cy]-v,[cx,cy]+v])
        ax.plot(*l.T,lw=3,color='white')
        ax.plot(*l.T,lw=1.1,color=NAVY)
    return ax
def colorbar(f,x,y,w,im,ticks=None):
    c=f.colorbar(im,cax=f.add_axes([x,y,w,.013]),orientation='horizontal',ticks=ticks)
    if ticks is not None:
        c.set_ticks(ticks,labels=[f'{v:g}'.replace('-','−') for v in ticks])
    c.ax.tick_params(length=2,pad=2,labelsize=8)
    return c
def shortgrid(ax):
    ax.grid(axis='y',color=PALE,lw=.6)
    ax.set_axisbelow(True)
def first(pulses,p):
    f=plate('01','Rounding the measured axes shifts the simulated voltage by 100 µV',
      'History A   •   positive x face reactive   •   0.80 × 0.80 × 0.10 µm   •   50 nm cubes   •   0.5 s steps   •   assumed fast-to-slow diffusivity ratio of 8')
    panel(f,.045,.794,'a    Indexed grains')
    grainmap(f,.083,.546,.151,p)
    txt(f,.045,.466,'Lines show in-plane c-axis projections.',8.3,MUTE)
    panel(f,.268,.794,'b    Rotated tensors')
    for i,(g,R) in enumerate(zip(p['labels'],p['ordered'])):
        y=.747-.148*i
        txt(f,.268,y,str(g),9.8,[TEAL,'#A86708'][i],True)
        txt(f,.336,y,'c = ('+', '.join(f'{a:.2f}' for a in R[:,2])+')',8.4,MUTE)
        D=R@np.diag([1,1,.125])@R.T
        for j,row in enumerate(D):
            txt(f,.302,y-.032-j*.026,' '.join(f'{v: .3f}' for v in row),9.0,family='DejaVu Sans Mono')
        txt(f,.265,y-.061,'D / D₀',8,MUTE)
    txt(f,.268,.466,'Tensor entries use the specimen frame.',8.3,MUTE)
    panel(f,.563,.794,'c    Positive-electrode response')
    ax=f.add_axes([.606,.564,.341,.143])
    ac=f.add_axes([.606,.721,.341,.046])
    ac.step([0,90,180,240,360],[1,.25,.5,0,0],where='post',c=NAVY,lw=1.5)
    ac.set(xlim=(0,360),ylim=(-.1,1.1),yticks=[0,1],xticks=[])
    ac.set_ylabel('mA',fontsize=8)
    a=pulses['full_trace']
    b=pulses['nearest_trace']
    ax.plot(a[:,0],a[:,2]*.001,color=TEAL,lw=1.9,label='Full')
    ax.plot(b[:,0],b[:,2]*.001,color=RUST,lw=1.3,ls='--',label='Nearest axis')
    ax.set(xlim=(0,360),xticks=[0,90,180,240,300,360],xlabel='Time (s)',ylabel='V − 4 V (mV)')
    ax.legend(frameon=False,ncol=2,fontsize=8,loc='upper right')
    ax.scatter([240],[a[a[:,0]==240,2][0]*.001],s=18,c=TEAL,zorder=5)
    shortgrid(ax)
    txt(f,.563,.466,'Full minus nearest at 240 s',8.6,MUTE)
    txt(f,.947,.466,f'{a[a[:,0]==240,2][0]-b[b[:,0]==240,2][0]:+.2f} µV',10,TEAL,True,ha='right')
    line(f,.045,.445,.955)
    data=pulses['full_240']
    lim=np.ceil(abs(data[...,1:]).max()*10)/10
    norm=AsinhNorm(linear_width=.012,vmin=-lim,vmax=lim)
    for i,x in enumerate([.083,.319,.551,.783]):
        panel(f,x-.032,.406,['d    Lithium concentration','e    Flux along x','f    Flux along y','g    Flux along z'][i])
        values=data[...,i]*(C if i==0 else 1)
        ax,im=map2(f,x,.171,.134,p,values,norm if i else None,'RdBu_r' if i else 'viridis')
        ax.set_xlabel('')
        if not i:
            cb=colorbar(f,x,.100,.134,im)
            cb.ax.ticklabel_format(useOffset=False,style='plain')
    txt(f,.045,.381,'240 s loaded    /    z = 0.025 µm',8.5,MUTE)
    txt(f,.287,.381,'All x and y coordinates in µm. The rust edge marks the wet face. Dark lines trace the grain contact.',8.5,MUTE)
    ticks=[-lim,-.1,-.02,0,.02,.1,lim]
    colorbar(f,.319,.100,.607,im,ticks=ticks)
    txt(f,.154,.122,'mol m⁻³',8.2,MUTE,ha='center')
    txt(f,.622,.122,'Signed flux (µmol m⁻² s⁻¹)   /   shared inverse hyperbolic sine scale',8.2,MUTE,ha='center')
    return f

def second(patches,views,effects):
    f=plate('02','What changes when the same wet area moves to the opposite face?',
      'Each comparison holds the current, shape and exposed area fixed. The signed contrast is measured orientation assignment minus its permutation.')
    panel(f,.045,.794,'a    Four nonoverlapping windows from one indexed section')
    names=['Original','Nearby','Balanced','Three grains']
    for i,(name,p) in enumerate(patches.items()):
        x=.047+i*.236
        grainmap(f,x,.594,.119,p,labels=False)
        txt(f,x,.554,names[i],9.3,b=True)
        ids,counts=np.unique(p['grain'],return_counts=True)
        txt(f,x,.526,' + '.join(map(str,counts))+' pixels',8.5,MUTE)
        for k,(g,donor) in enumerate(zip(ids,Z[name][-1])):
            txt(f,x+.13,.731-.038*k,f'{g}',8.5,[TEAL,'#A86708','#76659C'][k],True)
            txt(f,x+.169,.731-.038*k,f'← {donor}',8.4,MUTE)
    txt(f,.045,.486,'Arrows identify orientation donors. The first two windows exchange equal-area grains across windows. The last two exchange them internally.',8.6,MUTE)
    line(f,.045,.465,.955)
    panel(f,.045,.423,'b    Signed contrasts at 240 s')
    panel(f,.547,.423,'c    Reduction in contrast magnitude')
    chosen=[r for r in effects if r['setting']=='fine']
    y=np.arange(len(chosen))[::-1]
    a=f.add_axes([.145,.155,.332,.226])
    b=f.add_axes([.595,.155,.329,.226])
    for ax in [a,b]:
        ax.axvline(0,c=GREY,lw=.85)
        ax.set_ylim(-.7,7.7)
        ax.set_yticks(y)
        ax.spines['left'].set_visible(False)
        ax.tick_params(axis='y',length=0)
        for i in range(3):
            ax.axhline(1.5+2*i,c=PALE,lw=.6)
    for key,label,col,sym,dy in [('right','+x wet',BLUE,'o',.14),('left','−x wet',RUST,'s',-.14)]:
        a.errorbar([r[key+'_uV'] for r in chosen],y+dy,xerr=[r[key+'_allowance_uV'] for r in chosen],
            fmt=sym,color=col,ms=4,capsize=2,elinewidth=1,label=label)
    a.set_yticklabels([names[i//2]+'   '+r['history'] for i,r in enumerate(chosen)])
    a.set_xlabel('Ordered minus permuted (µV)')
    a.legend(ncol=2,fontsize=8,frameon=False,loc='lower center',bbox_to_anchor=(.5,.995))
    b.set_yticklabels([r['history'] for r in chosen])
    for y0,r in zip(y,chosen):
        x=r['shrinkage_uV']
        c=TEAL if r['lower_uV']>0 else RUST if r['upper_uV']<0 else GREY
        b.errorbar(x,y0,xerr=x-r['lower_uV'],fmt='o',color=c,ms=4,capsize=2)
    b.set_xlabel('|+x contrast| − |−x contrast| (µV)')
    txt(f,.595,.393,'Larger on −x',8.2,RUST,True)
    txt(f,.924,.393,'Smaller on −x',8.2,TEAL,True,ha='right')
    txt(f,.045,.081,'A and B exchange the first two currents. Bars sum mesh, step and solver allowances at 0.10 µm depth. These are numerical checks on related examples.',8.6,MUTE)
    return f

def stack(ax,a,shape,scale):
    # Orthogonal components projected onto a single oblique view. Color shows Jz.
    w=shape
    proj=np.array([[1.,-.235],[.54,.33],[0.,1.]])
    norm=AsinhNorm(linear_width=.003,vmin=-scale,vmax=scale)
    cm=plt.get_cmap('RdBu_r')
    offset=np.array([0.,w*.235])
    for n in range(4):
        shift=offset+np.array([0,n*w*.635])
        face=np.array([[0,0],[1,0],[1,1],[0,1]],float)
        ij=np.array(list(product(range(w),range(w))))
        cells=(ij[:,None,:]+face)@proj[:2]+shift
        c=cm(norm(a[:,:,n,3].ravel()))
        ax.add_collection(PolyCollection(cells,facecolors=c,edgecolors=c,linewidths=.22))
        frame=np.vstack((face,face[0]))*w@proj[:2]+shift
        ax.plot(*frame.T,c=NAVY,lw=.55)
        ax.plot(*frame[1:3].T,c=RUST,lw=1.4)
        v=a[1::3,1::3,n,1:].reshape(-1,3)@proj
        centers=np.array(list(product(np.arange(1,w,3)+.5,repeat=2)))@proj[:2]+shift
        ax.quiver(*centers.T,*v.T,color=NAVY,angles='xy',scale_units='xy',scale=.18,width=.005,
                 headwidth=3,headlength=4,minlength=0)
    # A reference arrow of 0.36 along x spans two cells in the projection.
    if ax.get_position().x0<.1:
        ax.quiver([.8],[-.12],[2.],[-.47],color=NAVY,angles='xy',scale_units='xy',
                  scale=1,width=.006,headwidth=3,headlength=4,minlength=0)
        ax.text(3.35,-.64,'0.36 along +x',fontsize=7.8,color=MUTE)
    ax.set(xlim=(-.5,w*1.54+.5),ylim=(-1.15,w*2.56))
    ax.set_aspect('equal')
    ax.axis('off')
    return mpl.cm.ScalarMappable(norm=norm,cmap=cm)
from itertools import product
def third(views,arms):
    f=plate('03','Depth and grain connectivity remain assumptions',
        'Balanced window   •   0.70 × 0.70 × 0.40 µm   •   +x face wet   •   measured rotations   •   history A   •   loaded at 240 s')
    panel(f,.045,.795,'a    Signed through-plane flux and projected 3D vectors')
    keys=['d40','split','rake+','rake-']
    selected=[r for r in arms if r['window']=='balanced' and r['texture']=='ordered' and r['history']=='A' and r['port']=='right']
    choose=lambda k:next(r for r in selected if r['setting']==k)
    scale=np.ceil(max(abs(views[k][...,3]).max() for k in keys)*100)/100
    for i,(k,name) in enumerate(zip(keys,['Vertical extrusion','Midplane resistance','Tilt toward +y','Tilt toward −y'])):
        x=.158+i*.227
        txt(f,x,.747,name,10,ha='center',b=True)
        r=choose(k)
        txt(f,x,.720,f"{r['load_uV']:.2f} µV    /    G = {r['G']:.3f}",8.4,MUTE,ha='center')
        ax=f.add_axes([x-.098,.334,.196,.374])
        m=stack(ax,views[k],14,scale)
    colorbar(f,.339,.298,.33,m,ticks=[-scale,-.01,0,.01,scale])
    txt(f,.045,.294,'Jz (µmol m⁻² s⁻¹)   /   inverse hyperbolic sine',8.5,MUTE)
    txt(f,.95,.294,'Rust edge    +x wet face',8.5,RUST,ha='right')
    line(f,.045,.252,.955)
    panel(f,.045,.215,'b    How to read the stack')
    txt(f,.045,.172,'The four slices show z = 0.025, 0.175, 0.225 and 0.375 µm,',9)
    txt(f,.045,.141,'from bottom to top. The gaps are enlarged for clarity.',9)
    txt(f,.045,.110,'Arrows project all components on the same oblique axes.',9)
    txt(f,.045,.079,'G is steady normalized x conductance from a separate solve.',9,MUTE)
    # Key with physical reference vector.
    k=f.add_axes([.43,.088,.112,.117])
    for label,v in zip('xyz',[[1.,-.235],[.54,.33],[0.,1.]]):
        x,y=v
        k.annotate('',(.93*x,.93*y),(0,0),arrowprops=dict(arrowstyle='->',color=NAVY,lw=1.2))
        k.text(x*1.1,y*1.1,'+'+label,va='center',ha='center')
    k.set(xlim=(-.3,1.4),ylim=(-.45,1.34),aspect='equal')
    k.axis('off')
    panel(f,.57,.215,'c    Effect of changing assumed depth')
    r=[choose(k) for k in ['d05','base','d20','d40']]
    ax=f.add_axes([.655,.117,.282,.07])
    ax.plot([q['depth_um'] for q in r],[q['load_uV'] for q in r],marker='o',ms=4,c=TEAL)
    ax.set_xticks([.05,.10,.20,.40])
    ax.ticklabel_format(useOffset=False,axis='y')
    ax.set_ylabel('µV')
    ax.set_xlabel('Column depth (µm)',labelpad=1)
    shortgrid(ax)
    return f


def fourth(patches,fields,effects):
    f=plate('04','Moving a wet patch along the same face',
        'Only the lower or upper half of the +x face reacts. Both masks have the same area, imposed current, outward normal and initial inventory.')
    panel(f,.045,.794,'a    Signed y flux in the measured grain assignment')
    txt(f,.045,.758,'History A    /    240 s loaded    /    z = 0.025 µm    /    50 nm cubes    /    rust segments mark the reacting boundary',9,MUTE)
    keys=['original_lower','original_upper','balanced_lower','balanced_upper']
    lim=np.ceil(max(abs(fields[k][...,2]).max() for k in keys)*10)/10
    norm=AsinhNorm(linear_width=.035,vmin=-lim,vmax=lim)
    for i,k in enumerate(keys):
        w,m=k.split('_')
        x=.084+i*.231
        txt(f,x+.068,.712,w.title()+'   /   '+m,9.5,b=True,ha='center')
        ax,im=map2(f,x,.487,.142,patches[w],fields[k][...,2],norm,'RdBu_r',port=None)
        L=.05*len(patches[w]['grain'])
        y=.0 if m=='lower' else .5*L
        ax.plot([L,L],[y,y+.5*L],c=RUST,lw=3.2,clip_on=False,zorder=10,solid_capstyle='butt')
        ax.set_xlabel('')
    colorbar(f,.39,.427,.528,im,ticks=[-lim,-.1,-.02,0,.02,.1,lim])
    txt(f,.045,.412,'Jy (µmol m⁻² s⁻¹)',9.2,b=True)
    txt(f,.045,.386,'Shared inverse hyperbolic sine scale',8.5,MUTE)
    line(f,.045,.365,.955)
    panel(f,.045,.326,'b    Effect of moving from lower to upper at 240 s')
    names=['Original A','Original B','Balanced A','Balanced B']
    lookup={(r['window'],r['history'],r['contrast']):r for r in effects}
    ax=f.add_axes([.15,.131,.515,.152])
    ax.axvline(0,c=GREY,lw=.9)
    for n,(contrast,col,marker) in enumerate([('ordered',TEAL,'o'),('no_contact',BLUE,'s'),('iso',GOLD,'D')]):
        data=[lookup[w,h,contrast] for w,h in product(['original','balanced'],'AB')]
        xs=np.array([r['fine_delta_uV'] for r in data])
        err=[r['allowance_uV'] for r in data]
        ax.errorbar(xs,np.arange(4)[::-1]+.21*(1-n),xerr=err,c=col,fmt=marker,ms=4,capsize=2,elinewidth=.9)
    ax.set_yticks(np.arange(4)[::-1],labels=names)
    ax.set(ylim=(-.48,3.48),xlabel='Upper minus lower voltage (µV)')
    ax.axhline(1.5,c=PALE,lw=.7)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y',length=0)
    txt(f,.700,.275,'●   Full tensor, finite resistance',9.1,TEAL,True)
    txt(f,.700,.239,'■   Full tensor, zero resistance',9.1,BLUE,True)
    txt(f,.700,.203,'◆   Isotropic, finite resistance',9.1,'#A86708',True)
    txt(f,.700,.158,'The homogeneous slab is symmetric.',8.5,MUTE)
    txt(f,.700,.127,'Bars sum numerical allowances on',8.5,MUTE)
    txt(f,.700,.096,'the 25 nm estimate for both masks.',8.5,MUTE)
    return f

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    p,_=reconstruct()
    data=io.BytesIO()
    with np.load(HERE/'section.npz') as ref,np.load(HERE/'views.npz') as views, \
         PdfPages(data,metadata={'CreationDate':None,'Title':'NMC811 Site 5 | 24Q'}) as pdf:
        for fn,argv in [(first,(ref,p['original'])),(second,(p,views,rows('effects.csv'))),
                        (third,(views,rows('arms.csv.gz'))),
                        (fourth,(p,np.load(HERE/'half_views.npz'),rows('half_effects.csv')))]:
            f=fn(*argv)
            pdf.savefig(f)
            plt.close(f)
    save(args.output,data.getvalue())
if __name__=='__main__':main()

