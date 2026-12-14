from art import *
from src.cathode_transport.design.kinetic import relative
from matplotlib.ticker import NullLocator
colors=[teal,orange,blue,berry]
def series():
 w=csv('MD_Trajectory_Manifest').query("stage=='production'")
 for r,col in zip(w.itertuples(),colors):
    q=csv('MSD_Tensors').query('label==@r.label')
    yield r,col,q
def panel_msd(ax,choice,key=False):
 xy(ax,'Lag time  (ps)',('Basal' if choice=='ab' else 'Axial')+' MSD  (Å²)')
 for r,col,q in series():
    ax.plot(q.lag,q[choice],c=col,lw=1.65,label=f'{r.seed}   {r.mean_T:.0f} K',ls='--' if r.T==300 else '-')
 ax.set_xscale('log');ax.set_xlim(.001,11);ax.set_ylim(0,ax.get_ylim()[1]*1.19)
 if key:ax.legend(fontsize=8,loc='upper left',ncol=2,handlelength=1.2,columnspacing=.85)
def motions():
 t=timer();w=csv('MD_Trajectory_Manifest').query("stage=='production'")
 f,a=panel('Lithium stays near its original sites over 20 ps' if w.hops.sum()==0 else 'Lithium motion and site changes in an ordered vacancy cell',
     'Li₀.₇₅CoO₂    /    CHGNet molecular dynamics    /    24 Li ions per run    /    Seed labels identify replicas. Temperatures are production means.',
     ['One Li trajectory  ·  seed 272','Motion in the basal plane','Motion along c','Energy stability','Sensitivity to the lag window','Excursions and site changes'])
 z=load('rep_272_1.0')
 d,_=relative(z['xyz_A'],z['cell_A'],z['atomic_numbers'])
 path=d[:,0,:];path-=path.mean(0)
 pos=a[0].get_position();a[0].remove()
 ax=f.add_axes([pos.x0+.012,pos.y0-.014,pos.width-.018,pos.height+.02],projection='3d')
 ax.view_init(23,-58);ax.set_proj_type('ortho')
 extent=np.ceil(abs(path).max()*10)/10
 for j,part in enumerate(np.array_split(path,4)):
    ax.plot(*part.T,lw=.32,color=[aqua,teal,blue,berry][j],alpha=.40,rasterized=True)
 for dim,k in zip([ax.xaxis,ax.yaxis,ax.zaxis],'xyz'):
    dim.set_ticks([-.5,0,.5]);dim.set_label_text(k+' (Å)',fontsize=9);dim.labelpad=-4
    dim.set_pane_color((.97,.98,.99,.7));dim.set_tick_params(labelsize=7.8,pad=-4)
 ax.set(xlim=(-extent,extent),ylim=(-extent,extent),zlim=(-extent,extent))
 ax.set_box_aspect([1,1,1],zoom=.94)
 panel_msd(a[1],'ab',True);panel_msd(a[2],'c')
 xy(a[3],'Elapsed time  (ps)','Energy change  (meV atom⁻¹)')
 x=a[4];chart(x);x.set(xticks=[0,1,2],xticklabels=['1–3','3–6','6–10'],xlabel='Lag window  (ps)',ylabel=r'Basal exponent  $\alpha$  (1)')
 x.axhline(0,c=grey,ls=':',lw=.85);x.axhline(1,c=ink,ls='--',lw=1)
 x.text(.04,.79,'Diffusive scaling',transform=x.transAxes,size=8.6)
 x.set_ylim(-.28,1.14)
 y=a[5];chart(y);y.set(xticks=np.arange(len(w)),xticklabels=w.seed.astype(str),xlabel='Replica seed',ylabel='Largest Li displacement  (Å)',ylim=(0,3.15))
 y.axhline(2.815,c=grey,ls='--',lw=1);y.text(.035,.82,'Basal site spacing',transform=y.transAxes,fontsize=8.8)
 for j,(r,c,q) in enumerate(series()):
    z=load(r.label);E=z['total_eV']
    a[3].plot(np.arange(0,len(E),50)*.001,((E-E[0])*1000/120)[::50],lw=.95,c=c,label=str(r.seed))
    tr=csv('Window_Diagnostics').query('label==@r.label')
    x.scatter(np.arange(3)+.075*(j-1.5),tr.alpha,s=32,c=c,edgecolor='white',lw=.6)
    y.bar(j,r.max_Li_A,color=c,width=.55)
 y.text(.035,.64,f'{int(w.hops.sum())} committed hops\n{int(w.ion_ps.sum()):,} ion·ps observed',transform=y.transAxes,va='top',size=9,color=navy)
 a[3].set_xlim(0,20)
 save(f,'MD','05_Atomic_Motion')
 done('MD_Figure',t)
def transfer():
 t=timer();w=csv('MD_Trajectory_Manifest').query("stage=='production'")
 f,a=panel('What each scale contributes to a transport prediction',
 'Separate material branches    /    LiCoO₂ tests the kinetic inputs. LiFePO₄ supplies evolving fields. Synthetic particles support design feedback.',
 ['LiCoO₂  ·  same atomic path','LiCoO₂  ·  motion in the plane','LiFePO₄  ·  evolving response','V9430  ·  normalized flux','Simulation feedback  ·  80 tests','Design verification  ·  64³'])
 xy(a[0],'Normalized path length (1)','Energy above initial state  (eV)')
 p=csv('CI5');v=csv('Potential_Validation')
 line(a[0],p.s,p.eV,teal,'DFT climbing band')
 line(a[0],p.s,v[v.label.str.startswith('CI5_')].relative_eV,orange,'CHGNet samples','s')
 a[0].legend(loc='upper center',fontsize=8);a[0].set_ylim(-.04,1.03)
 panel_msd(a[1],'ab');a[1].text(.96,.07,f'{int(w.hops.sum())} site changes\n{int(w.ion_ps.sum()):,} ion·ps',fontsize=8.6,ha='right',transform=a[1].transAxes)
 xy(a[2],'Scaled evolution time  (1)','Fast-axis conductance  (1)')
 b=csv('Probe_Admission').query("case=='baseline' and axis==fast_axis")
 for k,z in b.groupby('law'):
    z=z.sort_values('t')
    line(a[2],z.t,z.G,blue if k=='vacancy' else orange,'Vacancy law' if k=='vacancy' else 'Mixed-phase law')
 a[2].set_ylim(.23,1.07);a[2].legend(loc='upper right',fontsize=8);a[2].set_xticks(np.arange(5)*.02)
 view(a[3],load('V9430_base'),key='flux_magnitude')
 chart(a[4]);y=csv('Feedback_Improvement')
 for j,r in enumerate(y.itertuples()):
    line(a[4],[0,1],np.array([r.MAE,r.new_MAE])*1e3,[orange,teal][j],['Ridge','GP'][j])
 a[4].set(xlim=(-.2,1.2),xticks=[0,1],xticklabels=['Before','After'],xlabel='126 added simulations',ylabel='Conductance MAE  (10⁻³)',ylim=(2.,3.6));a[4].legend(loc='upper right')
 g=csv('Design_Decisions').sort_values('G64')
 ax=a[5];chart(ax);ax.set(yticks=np.arange(len(g)),yticklabels=[label(i) for i in g.id],xlabel='Conductance  (1)',xlim=(.46,.63),ylim=(-1.15,4.6))
 ax.yaxis.set_minor_locator(NullLocator())
 for j,r in enumerate(g.itertuples()):
    ax.plot([r.G64_stress,r.G64],[j,j],lw=1.6,color='#bccdd7')
    for val,c,tag,mark in [(r.G64,teal,'Nominal','o'),(r.G64_stress,orange,'Triple resistance','s')]:
        ax.scatter(val,j,c=c,label=tag if not j else None,marker=mark,s=29,zorder=3)
 ax.legend(ncol=2,loc='lower left',fontsize=8,columnspacing=1.,handlelength=.85)
 save(f,'Multiscale_Coupling','01_Flagship_Transfer')
 done('Transfer_Figure',t)
if __name__=='__main__':motions();transfer()

