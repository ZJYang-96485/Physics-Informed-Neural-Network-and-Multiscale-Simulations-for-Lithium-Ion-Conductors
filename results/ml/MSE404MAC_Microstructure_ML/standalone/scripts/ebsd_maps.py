"""Individual NMC811 Site 5 figure exports using the measured IPF map and W01/W03/W05.
Gott et al., Battery Imaging Library, doi:10.5281/zenodo.18037709, CC BY 4.0.
The two physical fields are modeled. See EBSD/README.md for provenance and limitations.
"""
from draw import mpl,plt,mt,np,json,R,D,Image,ImageFont,ImageDraw,font_manager,c,teal
from matplotlib import patheffects
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
from matplotlib.colors import ListedColormap
E=R/'EBSD'
data=np.load(D/'EBSD.npz')
info=json.loads((D/'EBSD.json').read_text())
gray=('#5B7478','#A8BDC0','#7C9799','#BBCACB','#6C898C','#95ADB0','#557174','#99AFB1','#829C9E')
void='#e9eef0'
titles=['Measured orientation','Registered grains','Local directional diffusivity','Simulated lithium flux']
def axes(f,x,y,w,h):
    return f.add_axes((x/6.5,y/6.5,w/6.5,h/6.5))
def key(f):
    # The displayed sector is already folded into the valid 30 to 90 degree wedge.
    a=axes(f,5.47,3.50,.98,1.35)
    pts=np.linspace(0,1,500)
    x,y=np.meshgrid(pts,pts)
    r=np.hypot(x,y)
    az=np.arctan2(y,x)
    h=1-np.minimum(r,1)**2
    spread=np.sqrt(np.maximum(0,1-h*h))
    t=np.clip((az-np.pi/6)/(np.pi/3),0,1)
    color=np.dstack((h,spread*(1-t),spread*t))
    color=np.sqrt(color/np.maximum(color.max(-1,keepdims=True),1e-10))
    a.imshow(np.dstack((color,((r<=1)&(az>=np.pi/6)).astype(float))),
             extent=(0,1,0,1),origin='lower',interpolation='bilinear')
    arc=np.linspace(np.pi/2,np.pi/6,200)
    a.plot(np.r_[0,np.cos(arc),0],np.r_[0,np.sin(arc),0],color=c,lw=.65)
    a.set(xlim=(-.08,1.16),ylim=(-.27,1.26));a.axis('off')
    for x,y,txt in [(0,-.14,'[0001]'),(0,1.145,'90°'),(.61,.203,'30°')]:
        a.text(x,y,txt,size=10.2,ha='left',va='center')
def scale(a,span,microns):
    f=microns/span
    a.add_patch(Rectangle((.039,.043),f+.046,.121,transform=a.transAxes,
                          lw=0,facecolor='white',alpha=.9,zorder=5))
    a.plot([.062,.062+f],[.077,.077],transform=a.transAxes,color=c,lw=2.75,solid_capstyle='butt',zorder=6)
    a.text(.062+f/2,.094,str(microns)+r' $\mathrm{\mu m}$',transform=a.transAxes,fontsize=12.5,
           ha='center',va='bottom',zorder=6)
def seams(g):
    lines=[]
    for ax in [0,1]:
        r=np.moveaxis(g,ax,0)
        i,j=np.nonzero((r[1:]!=r[:-1])&(r[1:]>=0)&(r[:-1]>=0))
        v=np.stack((np.c_[i+1,j],np.c_[i+1,j+1]),axis=1)
        lines.extend(v[:,:,::-1] if ax else v)
    return np.array(lines)*.05
def save(f,w,n):
    name=f'{w}_{n+1:02d}_'+titles[n].replace(' ','_')
    p=E/w
    p.mkdir(exist_ok=True,parents=True)
    for ext in ['pdf','svg','png']:
        meta={'Creator':'MSE 404 MAC','Title':titles[n]+' | NMC811 Site 5 '+w} if ext!='png' else {}
        cite='Derived from J. Gott et al., Battery Imaging Library, https://doi.org/10.5281/zenodo.18037709 (CC BY 4.0). Registered maps and computations by project.'
        if ext=='pdf':meta.update(CreationDate=None,Subject=cite)
        if ext=='svg':meta.update(Date=None,Description=cite)
        if ext=='png':meta['Description']=cite
        f.savefig(p/(name+'.'+ext),dpi=600,metadata=meta)
    file=p/(name+'.svg')
    file.write_text('\n'.join(line.rstrip() for line in file.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8',newline='\n')
    plt.close(f)
def plot(w,n):
    reg=info['windows'][w];g=data[w+'_g'];u=data[w+'_u']
    f=plt.figure(figsize=(6.5,6.5))
    a=axes(f,.765,.887,4.66,4.66)
    a.set_title(titles[n],fontsize=16.6,weight='bold',pad=16,loc='left')
    if n:
        a.set_title(w,fontsize=12,color=teal,weight='bold',pad=16,loc='right')
    L=3.6
    if n==0:
        rgb=data['rgb']
        assert rgb.shape==(449,449,3)
        left=7.5;span=22.45
        a.imshow(rgb,extent=(left,left+span,span,0),interpolation='nearest')
        x,y=np.array([reg['x_px'],reg['y_px']])*.05
        for col,thickness in [('white',4.2),(teal,2.3)]:
            a.add_patch(Rectangle((x,y),L,L,edgecolor=col,facecolor='none',lw=thickness))
        a.annotate(w,(x+L*.5,y),xytext=(x+L*.5,y-2.15),ha='center',fontsize=13.2,
            color='white',arrowprops=dict(arrowstyle='-',color='white',lw=1.4),
            path_effects=[patheffects.withStroke(linewidth=2.8,foreground=c)])
        a.set(xlim=(left,left+span),ylim=(span,0),xticks=[10,15,20,25],yticks=[0,5,10,15,20])
        key(f);scale(a,span,5)
    else:
        assert g.shape==(72,72) and np.sum(g>=0)==reg['indexed']
        if n==1:
            # Preserve the historical neutral ID palette. Fills need not be unique.
            field=np.ma.masked_where(g<0,(g*419+7)%len(gray))
            cmap=ListedColormap(gray);limits=(0,len(gray)-1)
        elif n==2:
            K=np.eye(3)[None,:,:]-.8*np.einsum('ni,nj->nij',u,u)
            k=K[:,0,0]-K[:,0,2]**2/K[:,2,2]
            field=np.ma.masked_where(g<0,k[g]);limits=(.2,1)
            assert np.isclose(field.mean(),reg['mean_kxx'])
            cmap=mpl.colormaps['cividis']
        else:
            mag=np.linalg.norm(data[w+'_j'],axis=-1)
            assert np.array_equal(np.isfinite(mag),(g>=0).repeat(3,0).repeat(3,1))
            field=np.ma.masked_invalid(mag);limits=(0,1.5);cmap=mpl.colormaps['magma']
            assert (mag>1.5).sum()==reg['active_above_scale']
        im=a.imshow(field.T,extent=(0,L,L,0),cmap=cmap.with_extremes(bad=void),
                    vmin=limits[0],vmax=limits[1],interpolation='nearest')
        a.add_collection(LineCollection(seams(g),colors=c if n!=3 else 'white',linewidths=.49,
                         alpha=[0,.74,.54,.46][n],zorder=2))
        a.set(xlim=(0,L),ylim=(L,0),xticks=np.linspace(0,L,5),yticks=np.linspace(0,L,5))
        if n==1:scale(a,L,1)
        else:
            bx=axes(f,5.56,.917,.145,4.6)
            cb=f.colorbar(im,cax=bx,ticks=[.2,.4,.6,.8,1.] if n==2 else [0,.3,.6,.9,1.2,1.5],
                    format='%.1f',extend='max' if n==3 else 'neither',extendfrac=.037)
            cb.ax.minorticks_off()
            cb.ax.tick_params(labelsize=10.6,length=3,width=1,right=True,left=False,pad=4,direction='out')
            cb.outline.set_linewidth(.85)
            cb.solids.set_rasterized(False);cb.solids.set_edgecolor('face');cb.solids.set_linewidth(.67)
            cb.set_label(r'$D_{xx}^{(2\mathrm{D})}/D_{ab}$' if n==2 else r'$|\mathbf{J}|L/(D_{ab}\Delta c)$',size=13.5,labelpad=5)
    a.set(aspect='equal',xlabel=r'$x$ ($\mathrm{\mu m}$)',ylabel=r'$y$ ($\mathrm{\mu m}$)')
    a.xaxis.labelpad=4;a.yaxis.labelpad=3
    a.tick_params(which='major',length=6,width=1.55,labelsize=11.7,pad=4)
    a.tick_params(which='minor',length=3.1,width=1.05)
    for k in (a.xaxis,a.yaxis):
        k.set_major_formatter(mt.FormatStrFormatter('%.1f' if n else '%.0f'))
        k.set_minor_locator(mt.AutoMinorLocator(3 if n else 5))
    for spine in a.spines.values():spine.set_linewidth(1.8)
    save(f,w,n)
def contact():
    canvas=Image.new('RGB',(3200,2385),'white')
    for row,w in enumerate(info['windows']):
        for col,p in enumerate(sorted((E/w).glob('*.png'))):
            im=Image.open(p).convert('RGB')
            im.thumbnail((795,795),Image.Resampling.LANCZOS)
            canvas.paste(im,(col*800,row*795))
    canvas.save(E/'Preview.png',dpi=(300,300))
if __name__=='__main__':
    for w in info['windows']:
        for n in range(4):plot(w,n)
    contact()
