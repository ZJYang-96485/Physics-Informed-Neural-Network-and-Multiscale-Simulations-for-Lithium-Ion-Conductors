from style import *
from matplotlib.ticker import MaxNLocator
from matplotlib.colors import TwoSlopeNorm
from scipy.ndimage import map_coordinates
from PIL import Image
from matplotlib.lines import Line2D
import io
navy='#183754';blue='#3c6f9f';aqua='#61b4ae';gold='#cf9130';berry='#934267'
candidates={34:teal,12:orange,32:blue,9430:berry,9548:gold,9618:'#7c7ca5',9313:'#528575'}
def panel(titletext,sub,items):
    f,a=layout(titletext,sub,3,len(items)//3,w=11.75,h=8.9 if len(items)==6 else 4.84)
    for ax,head in zip(a,items):title(ax,head)
    return f,a
def xy(ax,x,y):
    chart(ax);ax.set(xlabel=x,ylabel=y);ax.xaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_locator(MaxNLocator(5))
def label(i):return ('U' if i<60 else 'V')+str(i)
def blockplot(ax,d,v,cm,lim,lab,bartext='1 μm',length=.25,cut=True):
    surface(ax,d,v,cm,lim,cut);triad(ax);scale(ax,bartext,length);bar(ax,cm,lim,lab)
def view(ax,d,key,lim=(0,1.6),cmap=flux,lab=r'$|\mathbf{j}|$  (1)',**kw):
    blockplot(ax,d,d[key],cmap,lim,lab,**kw)
def colorbar(ax,cmap,lim,lab):
    bar(ax,cmap,lim,lab)
def line(ax,x,y,c,tag=None,mark='o',**kw):ax.plot(x,y,color=c,marker=mark,lw=1.8,ms=4.2,mec='white',mew=.55,label=tag,**kw)
def heat(ax,A,x,y,cm,lim,fmt):
    ax.set_position([ax.plotbounds[0]+.01,ax.plotbounds[1],ax.plotbounds[2],ax.plotbounds[3]])
    ax.imshow(A,aspect='auto',cmap=cm,vmin=lim[0],vmax=lim[1])
    ax.set(xticks=range(len(x)),xticklabels=x,yticks=range(len(y)),yticklabels=y)
    ax.tick_params(top=False,right=False,length=0,labelsize=8.5)
    for s in ax.spines.values():s.set_visible(False)
    for (i,j),v in np.ndenumerate(A):
        color=cm(Normalize(*lim)(v));lum=np.dot(color[:3],[.2126,.7152,.0722])
        ax.text(j,i,fmt.format(v),ha='center',va='center',size=8.6,color='white' if lum<.5 else ink)
def animate(f,save_as,fps=4):
    p=P/'Animations';p.mkdir(exist_ok=True)
    frames=[]
    for fig in f:
        out=io.BytesIO();fig.savefig(out,format='png',dpi=116)
        frames.append(Image.open(out).convert('RGB'));plt.close(fig)
    frames[0].save(p/(save_as+'.gif'),save_all=True,append_images=frames[1:],duration=round(1000/fps),loop=0,optimize=True)
def render_uptake():
    data=[load(f'U{i}_pulse') for i in [34,12]]
    for j,time in enumerate(data[0]['time']):
        f,a=panel('Lithium uptake and release in matched 4 μm particles',f'Simulation     /     Scaled time  {time:.3f}     /     Reservoir fraction  {1-int(data[0]["release"][j])}',['U34','U12','Mean particle response'])
        ax=a[2];xy(ax,r'Scaled time  $t^*$  (1)','Mean uptake fraction (1)')
        for k,d in enumerate(data):
            blockplot(a[k],d,d['C'][j],cold,(0,1),r'Local fraction  $u$  (1)')
            ax.plot(d['time'][:j+1],d['C'].mean(1)[:j+1],color=[teal,orange][k],lw=2,label=['U34','U12'][k])
            ax.scatter(time,d['C'][j].mean(),color=[teal,orange][k],s=34)
        ax.axvline(.6,ls=':',c=grey);ax.set(xlim=(0,1.15),ylim=(0,1));ax.legend(loc='lower center')
        yield f
def particle():
    f,a=panel('U34 and U12 share the same outer dimensions','NMC811-inspired simulation    /    Orthographic cutaways    /    Each grain has a discrete crystallographic frame',
          ['U34  ·  grain domains','U34  ·  local x transport','U34  ·  current paths','U12  ·  grain domains','U12  ·  local x transport','U12  ·  current paths'])
    for j,i in enumerate([34,12]):
        d=load(f'U{i}_base');u,v,w=a[3*j:3*j+3]
        surface(u,d,(d['grain_id']*7)%18,pal,(0,18),True,True);triad(u);scale(u,'1 μm')
        annotate(u,f'{len(np.unique(d["grain_id"]))} grains  ·  {len(d["grain_id"])/len(d["labels"])**3:.1%} active volume')
        blockplot(v,d,d['diffusion_tensor'][:,0,0],cold,(.125,1),r'$D^*_{xx}$  (1)')
        z=load(f'U{i}_n32');lines=trace(z,5);paths(w,z,lines,(0,1.6));bar(w,flux,(0,1.6),r'$|\mathbf{j}|$  (1)');scale(w,'1 μm')
        vtk(F/f'U{i}_steady.vtk',z)
    save(f,'3D_Microstructures','09_Grains_and_current_paths')
    f,a=panel('Higher through-flow coexists with less uniform uptake','Matched 4 μm particles    /    Left and center use a two-cap drive. Right uses a uniform external bath at scaled time 0.12.',
          ['U34  ·  flux magnitude','U34  ·  midplane vectors','U34  ·  uptake','U12  ·  flux magnitude','U12  ·  midplane vectors','U12  ·  uptake'])
    for j,i in enumerate([34,12]):
        u,v,w=a[3*j:3*j+3];d=load(f'U{i}_n32')
        view(u,d,'flux_magnitude')
        J=dense(d,d['flux_vector'])[:,:,16].transpose(1,0,2)
        section(v,d,d['concentration'],cold,(0,1))
        x,y=np.meshgrid((np.arange(32)+.5)/32,(np.arange(32)+.5)/32)
        sl=np.s_[1::3,1::3]
        v.quiver(x[sl],y[sl],J[sl][...,0],J[sl][...,1],angles='xy',scale_units='xy',scale=16,width=.005,headwidth=3.5,color='#f18640')
        v.set(xticks=[],yticks=[],xlabel='',ylabel='');bar(v,cold,(0,1),r'Driven fraction  $u$  (1)')
        z=load(f'U{i}_pulse');blockplot(w,z,z['C'][3],cold,(0,.75),r'Bath response  $u$  (1)')
    save(f,'Flux_Fields','10_Flagship_Flux_and_Uniformity')
    f,a=panel('Boundary resistance can reverse the transport ranking','Dimensionless simulation    /    β₀ = 0.06    /    The exchange test on the right uses the same reservoir history for both designs.',
          ['Matched resistance sweep','Refined crossover','Exchange and reversal'])
    w=csv('Interface_Crossover')
    xy(a[0],r'Normal resistance  $\beta/\beta_0$  (1)',r'Through-flow  $G_x$  (1)')
    xy(a[1],r'Normal resistance  $\beta/\beta_0$  (1)',r'$10^3(G_{34}-G_{12})$  (1)')
    xy(a[2],r'Scaled time  $t^*$  (1)','Mean uptake fraction (1)')
    q=csv('Release_History').query('n==24')
    for i,c in [(34,teal),(12,orange)]:
        z=w[w.id==i];line(a[0],z.r,z.fine_G,c,label(i))
        r=q[q.id==i];a[2].plot(r.time,r['mean'],color=c,lw=1.8,label=label(i),ls='-' if i==34 else '--')
    a[2].axvline(.6,color=grey,ls=':',lw=1)
    a[2].text(.08,.80,'Uptake',transform=a[2].transAxes);a[2].text(.66,.8,'Release',transform=a[2].transAxes)
    a[0].legend();a[2].legend(loc='lower center')
    a[1].axhline(0,lw=.9,color=grey)
    for (n,z),color in zip(csv('Independent_Refinement').groupby('n'),[aqua,blue,berry,navy]):
        r=z.pivot(index='r',columns='id',values='G').query('.69<r<.86')
        line(a[1],r.index,1e3*(r[34]-r[12]),color,f'{n}³')
    a[1].legend(fontsize=8,loc='upper left',ncol=2,columnspacing=.7,handlelength=1.2)
    save(f,'Candidate_Comparisons','11_Crossover_and_release')
def phasebox(ax,k,s,key):
    d=load(f'probe_{k}_{s}_1_vacancy');arr=d[key]
    # Center the cutaway within the fixed projected field of view.
    u,v=([cold,(0,1)] if key=='composition' else [flux,(0,.88)])
    surface(ax,{'labels':np.zeros(arr.shape,int)},arr.ravel(),u,v,True)
    ax.set(xlim=(-.93,.93),ylim=(-.98,.98))
    ax.plot([.33,.33+1/3],[-.91,-.91],color=ink,lw=2);ax.text(.5,-.875,'10 nm',size=8,ha='center')
    bar(ax,u,v,'Li site fraction (1)' if key=='composition' else r'Probe $|\mathbf{j}|$  (1)')
def render_phase():
    q=csv('Probe_Admission').query("case=='baseline' and axis==1 and law=='vacancy'").sort_values('step')
    for k in range(9):
        f,a=panel('A moving phase boundary redistributes probe flux',f'LiFePO₄ benchmark    /    Scaled evolution time  {k*.01:.2f}    /    One-way transfer to a separate linear probe',
        ['Composition','Instantaneous probe','Directional response'])
        phasebox(a[0],'baseline',k,'composition');phasebox(a[1],'baseline',k,'norm')
        xy(a[2],'Scaled evolution time (1)',r'Probe $G_y$  (1)')
        r=q.iloc[:k+1];line(a[2],r.t,r.G,teal);a[2].set(xlim=(-.003,.083),ylim=(.29,.62))
        yield f
def phaseplots():
    f,a=panel('Phase separation concentrates flux within the particle','LiFePO₄ benchmark    /    Conserved site fraction at the top, separate y-directed probe below    /    Common 30 nm domain',
        [f'{key}  ·  s = {t:.2f}' for key in ['Composition','Probe flux'] for t in [0,.04,.08]])
    for j,ax in enumerate(a):phasebox(ax,'baseline',[0,4,8][j%3],'composition' if j<3 else 'norm')
    save(f,'Phase_Field','07_Composition_to_probe')
    f,a=panel('Phase kinetics and the probe law both affect the response','Closed periodic concentration evolution    /    Independent frozen-state probes    /    All clocks are dimensionless',
        ['Energy dissipation','Fast-axis transport','Loss of connected volume'])
    xy(a[0],'Scaled evolution time (1)',r'Free energy density  $f^*$  (1)')
    xy(a[1],'Scaled evolution time (1)',r'Probe conductance  $G$  (1)')
    xy(a[2],'Scaled evolution time (1)','Spanning volume fraction (1)')
    q=csv('Probe_Admission').query('axis==fast_axis')
    for k,c,l in [('baseline',teal,'Baseline'),('isotropic',blue,'Isotropic M'),('rotated',orange,'Rotated'),('stiff',berry,'Stiffer interface')]:
        w=q[(q.case==k)&(q.law=='vacancy')].sort_values('t')
        r=csv('Phase_Field_History');r=r[r.tag==k+'_3D_48_50']
        line(a[0],r.t,r.energy,c,l)
        line(a[1],w.t,w.G,c,l)
        line(a[2],w.t,w.connected_fraction,c,l)
    r=q[q.law=='symmetric'].sort_values('t')
    line(a[1],r.t,r.G,grey,'Mixed-phase law',ls='--')
    a[0].legend(fontsize=8);a[1].legend(handles=[a[1].lines[-1]],loc='upper right',fontsize=8);a[2].set_ylim(-.03,1.05)
    save(f,'Multiscale_Coupling','08_Phase_dynamics')
if __name__=='__main__':
    t=timer();particle();phaseplots()
    if '--static' in sys.argv:sys.exit()
    animate(render_uptake(),'U34_U12');animate(render_phase(),'Phase_Probe',2)
    done('Art',t)
