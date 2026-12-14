from art import *
from src.cathode_transport.design.kinetic import relative
from skimage.measure import marching_cubes
from scipy.ndimage import spline_filter
import itertools
def stage():
    q=L/'Band_Frozen.json'
    return json.loads(q.read_text())['selected'] if q.exists() else 'NEB5'
def valence():
    z=load('vacancy_charge');a=z['vac_final'].astype('d')
    tag='saddle90' if 'saddle90' in z else 'vac_bridge'
    b=z[tag].astype('d');inv=np.linalg.inv(z['cell'])
    def sample(rho,p):
        h=(p@inv)*rho.shape
        return map_coordinates(rho,np.moveaxis(h,-1,0),order=3,mode='grid-wrap')
    u=np.linspace(-2.4,2.4,241)
    y,h=np.meshgrid(u,u)
    xyz=np.stack([np.full_like(y,1.4075),y,h],axis=-1)
    A=sample(a,xyz);B=sample(b,xyz);diff=B-A
    np.savez_compressed(F/'Density_Section.npz',u=u,rho=A,rho2=B,delta=diff,tag=tag)
    f,ax=panel('The oxygen environment changes at the bottleneck','Li₀.₇₅CoO₂    /    '+('Climbing image' if tag=='saddle90' else 'Straight midpoint')+' relative to the translated endpoint    /    125 valence electrons in each periodic cell',
               ['Density at the bottleneck','Density difference','Paired isosurfaces'])
    for i,(q,cm,lim,lab) in enumerate([(B,cold,(0,1.2),r'$\rho$  (e Å$^{-3}$)'),(diff,plt.cm.RdBu_r,(-.4,.4),r'$\Delta\rho$  (e Å$^{-3}$)')]):
        v=ax[i];v.imshow(q,cmap=cm,extent=(-2.4,2.4,-2.4,2.4),origin='lower',vmin=lim[0],vmax=lim[1])
        v.contour(u,u,B,levels=[.065,.18,.55],colors=[grey if i==0 else '#53545e'],alpha=.69,linewidths=.48)
        v.set(xticks=[],yticks=[],xlabel='',ylabel='')
        v.plot([1.1,2.1],[-2.1,-2.1],lw=2,c=ink);v.text(1.6,-1.97,'1 Å',ha='center',size=8)
        bar(v,cm,lim,lab)
    u=np.linspace(-2.5,2.5,58);x=np.stack(np.meshgrid(u,u,u,indexing='ij'),axis=-1)
    arr=sample(b-a,x+[1.4075,0,0]);cl=[];verts=[];dep=[]
    from matplotlib.colors import to_rgb
    for c,sgn in [(orange,1),(blue,-1)]:
        vert,faces,norm,_=marching_cubes(arr*sgn,level=.28,step_size=1)
        p=(vert[faces]/(len(u)-1)-.5)*5
        col=np.array(to_rgb(c))*(.6+.4*np.abs(norm[faces].mean(1)@cam))[:,None]
        verts.extend(p@proj);dep.extend(p.mean(1)@cam);cl.extend(col)
    order=np.argsort(dep);v=ax[2]
    v.add_collection(PolyCollection(np.array(verts)[order],facecolors=np.array(cl)[order],edgecolors='face',lw=.23,rasterized=True))
    v.set(xlim=(-3.8,3.8),ylim=(-3.7,3.7),aspect='equal');v.axis('off')
    v.plot([1.8,2.8],[-3.33]*2,color=ink,lw=2);v.text(2.3,-3.11,'1 Å',ha='center',size=8)
    for j,(c,s) in enumerate([(orange,'+0.28'),(blue,'−0.28')]):v.text(.26+.48*j,-.086,s+' e Å$^{-3}$',transform=v.transAxes,color=c,weight='bold',ha='center',size=9.5)
    save(f,'DFT','04_Charge')
def stiffness():
    f,a=panel('Displacing Li along c costs more energy near equilibrium','Stoichiometric LiCoO₂    /    Fixed cell, PBE, zero Hubbard correction    /    These displacements probe local stiffness',
          ['Small displacements','Restoring force','Displacement response'])
    x=csv('Stoichiometric_Response')
    xy(a[0],'Displacement (Å)',r'$\Delta E$  (meV)')
    xy(a[1],'Displacement (Å)',r'Projected force (eV Å$^{-1}$)')
    xy(a[2],'Sampling setting',r'Local stiffness (eV Å$^{-2}$)')
    for j,c in enumerate([teal,orange]):
        r=x[(x.k==4)&(x.cut_Ry==105)&(x.axis.isin(['ref',['ab','c'][j]]))].sort_values('step_A')
        s=['ab plane','c axis'][j]
        u=np.linspace(-.04,.04,100)
        k=np.dot(r.dE_meV,r.step_A**2)/np.sum(r.step_A**4)
        a[0].plot(u,k*u**2,color=c,lw=1.6,label=s);a[0].scatter(r.step_A,r.dE_meV,color=c,s=24,edgecolors='white',lw=.65,zorder=3)
        line(a[1],r.step_A,r[['Fx','Fz'][j]],c,s)
        z=x[(x.step_A==.04)&(x.axis==['ab','c'][j])]
        line(a[2],range(3),z.stiffness,c,s)
        a[2].scatter(range(3),2*z.dE_meV/.04**2/1000,facecolors='none',marker='s',edgecolors=c,s=70,linewidths=1)
    for ax in a[:2]:ax.set_xticks([-.04,-.02,0,.02,.04])
    a[0].legend(fontsize=8,loc='upper center')
    a[2].set(xticks=range(3),xticklabels=['90 Ry\n4 × 4 × 2','105 Ry\n4 × 4 × 2','105 Ry\n6 × 6 × 2'],xlabel='',ylim=(0,7.2))
    a[2].legend(loc='center right')
    save(f,'DFT','02_Electronic_response')
def pathplot():
    f,a=panel('Relaxing the vacancy path lowers the energy maximum','Li₀.₇₅CoO₂    /    One periodic basal vacancy    /    O3 model at fixed cell volume    /    Energy zero is the initial configuration',
        ['Basal projection','Path energy','Force convergence'])
    b=load('vacancy');z=load(stage());q=csv('NEB_Iteration')
    ax=a[0];xy(ax,'Basal x (Å)','Basal y (Å)')
    p=b['initial_A'];H=b['cell_A']
    for i,j,k in itertools.product(range(-2,3),repeat=3):
        for r,s in zip(p+np.array([i,j,k])@H,b['species']):
            if -1.8<r[0]<4.6 and -2.86<r[1]<2.86 and abs(r[2])<1.85:
                color={'Li':teal,'O':'#cf755b'}[s]
                ax.scatter(*r[:2],color=color,s=99 if s=='Li' else 120,ec=ink if s=='Li' else 'white',lw=.7,alpha=1 if s=='Li' else .75,zorder=4 if s=='Li' else 1,marker='o' if r[2]>=0 else 'D')
    ax.scatter(2.815,0,s=104,facecolor='white',ec=teal,lw=1.4)
    ax.annotate('',xy=(2.6,0),xytext=(.22,0),arrowprops=dict(arrowstyle='->',lw=2.2,color=navy))
    ax.text(1.4,.17,'2.815 Å',size=8.6,ha='center');ax.text(-.06,-.54,'Li',size=8.8,ha='center');ax.text(2.83,-.54,'Vacancy',size=8.6,ha='center')
    ax.set(xlim=(-1.65,4.55),ylim=(-2.92,2.92),aspect='equal')
    xy(a[1],'Normalized path length (1)',r'$\Delta E$  (eV)')
    w=csv('Straight_Path');a[1].scatter(w.s,w.delta_eV,color=orange,marker='D',label='Fixed samples',s=30,zorder=5)
    r=csv(stage());line(a[1],r.s,r.eV,teal,'Climbing band' if stage()!='NEB5' else 'Relaxed band')
    a[1].set_ylim(-.06,1.48);a[1].legend(loc='upper left',fontsize=8.2)
    xy(a[2],'Band iteration',r'Largest error (eV Å$^{-1}$)')
    count=0
    for (tag,y),c in zip(q.groupby('stage',sort=False),[blue,teal,orange]):
        ii=count+y.iteration;line(a[2],ii,y.maximum,c,tag)
        a[2].plot([ii.min(),ii.max()],[.06 if tag=='NEB5' else .025]*2,ls='--',lw=1,c=c)
        count+=len(y)
    a[2].set_yscale('log');a[2].legend(loc='best',fontsize=8)
    save(f,'DFT','03_Migration')
def kmc():
    f,a=panel('Site exclusion reduces tracer motion on a triangular lattice','Kinetic Monte Carlo    /    Equal energies and rates    /    12 independent replicas per condition    /    Periodic winding in two directions',
              ['Accessible hops','Correlation factor','Immediate returns'])
    ax=a[0];xy(ax,'x / site spacing (1)','y / site spacing (1)')
    lattice=np.array([[1.,0],[-.5,np.sqrt(.75)]])
    for i,j in itertools.product(range(-3,4),repeat=2):
        p=np.array([i,j])@lattice
        if np.max(abs(p))>2.3:continue
        if i==j==0:ax.scatter(*p,facecolors='white',edgecolors=teal,lw=2,s=115)
        else:
            ax.scatter(*p,s=48,color=blue,edgecolors='white',lw=.55)
            if np.linalg.norm(p)<1.05:ax.annotate('',xy=.16*p,xytext=.84*p,arrowprops=dict(arrowstyle='->',color=orange,lw=1.2))
    ax.set(xlim=(-2.4,2.4),ylim=(-2.25,2.25),aspect='equal')
    r=csv('KMC_Replicas');s=csv('KMC_Correlation')
    rng=np.random.default_rng(63)
    for j,(ax,y,lab) in enumerate([(a[1],'correlation','Tracer / random walk (1)'),(a[2],'back','Return fraction (1)')]):
        chart(ax);ax.set(ylabel=lab,xticks=[0,1],xticklabels=['6.25%','25%'],xlabel='Vacant sites (%)',xlim=(-.47,1.47))
        for l,(n,c) in enumerate([(12,teal),(20,orange)]):
            for k,p in enumerate([.0625,.25]):
                z=r[(r.n==n)&(r.pv==p)][y];x=k-.13+.26*l
                ax.scatter(x+rng.uniform(-.06,.06,len(z)),z,color=c,alpha=.62,edgecolors='white',lw=.5,label=f'{n} × {n}' if k==0 else None)
                ax.plot([x-.085,x+.085],[z.mean()]*2,c=navy,lw=1.9)
                if not j:
                    u=s[(s.n==n)&(s.pv==p)].iloc[0];ax.plot([x]*2,[u.lo,u.hi],color=navy,lw=1.1)
    a[1].legend(loc='upper left',fontsize=8)
    a[2].axhline(1/6,color=grey,ls='--');a[2].text(.97,.08,'Uncorrelated 1/6',transform=a[2].transAxes,ha='right',size=8.5)
    save(f,'MD','06_Exclusion')

if __name__=='__main__':
    t=timer();stiffness();pathplot();valence();kmc();done('Atomic_Figures',t)
