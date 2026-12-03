"""Six attributed UIUC scientific figures;reads saved cases,never solves."""
import sys,os,json
sys.dont_write_bytecode=True
from preflight import OUT,A
os.environ['MPLCONFIGDIR']=str(OUT/'runtime/matplotlib')
import numpy as np,pandas as pd,matplotlib.pyplot as plt
from PIL import Image
from matplotlib.patches import Rectangle,Patch
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap,BoundaryNorm,LinearSegmentedColormap
import matplotlib.patheffects as pe
N,O,G='#13294B','#E84A27','#737B86';BLOCKS=['O'+format(i,'03b') for i in range(8)]
COLORS=['#13294B','#2B4C7E','#527BA5','#8FA7C2','#E84A27','#BB3C20','#F27752','#B58C7A'];COLOR=dict(zip(BLOCKS,COLORS));FIG=OUT/'figures'

def save(fig,name,caption):
    # Add result-specific findings below, so captions stand alone in a report.
    summary=json.loads((OUT/'scientific_summary.json').read_text())
    spatial=pd.read_csv(OUT/'spatial_block_summary.csv')
    rows=spatial[(spatial.stage=='primary')&(spatial.size_vox==summary['largest_ROI_vox'])]
    finding={
      'CP22C_01_octant_sampling':'The eight 126³ blocks tile 100% of the acquired image; they remain separate boundary-driven calculations of one specimen.',
      'CP22C_02_transport_vs_ROI_size':'Nine of 24 largest-size comparisons fail the 5% convergence rule; individual octants have not all converged.',
      'CP22C_03_spatial_distribution':'Largest-block spatial relative ranges are '+', '.join(f'{r.axis}: {100*r.relative_range:.1f}%' for r in rows.itertuples())+'; all exceed 5%.',
      'CP22C_04_paired_CBD':'All 24 reconstruction pairs exceed the 5% threshold, with lower transport for omega = 0.99. Here f = D_eff/D0 is dimensionless.',
      'CP22C_05_boundary_sensitivity':'All 24 boundary-condition pairs meet the 5% threshold at 126³.',
      'CP22C_06_RVE_acceptance_dashboard':'Numerical and boundary gates pass; size, spatial and CBD gates fail. Full-coating physical coverage is not established.'
    }[name]
    from write_reports import write
    fig.savefig(FIG/(name+'.png'),dpi=230);fig.savefig(FIG/(name+'.svg'))
    write('figures/'+name+'_caption.md',finding+'\n\n'+caption)
    plt.close(fig)

def main():
    FIG.mkdir(exist_ok=True);plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titleweight':'bold','axes.labelcolor':N,'text.color':N,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False,'svg.fonttype':'none'})
    p=json.loads((OUT/'RVE_protocol_v1.json').read_text());s=json.loads((OUT/'scientific_summary.json').read_text());rois=pd.read_csv(OUT/'roi_sampling_manifest.csv');d=pd.read_csv(OUT/'per_ROI_transport_results.csv');d=d[d.accepted];largest=p['largest_ROI_vox'];sizes=p['native_ROI_sizes'];primary=d[d.stage=='primary'];source=A/'sources/nmc-1-uncal-withcbd-w001-binarized.tif';directions=['z','y','x']
    fig,axs=plt.subplots(1,2,figsize=(10.8,5.4),layout='constrained')
    styles={sizes[0]:(N,'--'),sizes[1]:(O,':'),largest:('#555555','-')}
    for zbit,ax in enumerate(axs):
        with Image.open(source) as im:im.seek(63+126*zbit);a=np.array(im)
        ax.imshow(a,origin='lower',extent=[0,100.296,0,100.296],interpolation='nearest',cmap=ListedColormap(['white',N,O]),norm=BoundaryNorm([-.5,.5,1.5,2.5],3))
        ax.axvline(50.148,color='#555555',lw=.9);ax.axhline(50.148,color='#555555',lw=.9)
        for ybit in [0,1]:
            for xbit in [0,1]:
                block=f'O{zbit}{ybit}{xbit}'
                for size in sizes:
                    r=rois[(rois.octant==block)&(rois.size_vox==size)].iloc[0];color,style=styles[size];rect=Rectangle((r.origin_x*.398,r.origin_y*.398),size*.398,size*.398,fill=False,edgecolor=color,linestyle=style,lw=1.5);rect.set_path_effects([pe.Stroke(linewidth=3.2,foreground='white'),pe.Normal()]);ax.add_patch(rect)
                ax.text((xbit*126+63)*.398,(ybit*126+63)*.398,block,ha='center',va='center',weight='bold',bbox=dict(facecolor='white',edgecolor='none',alpha=.9,pad=2))
        ax.set(title=f'{"a" if zbit==0 else "b"}  {"Low" if zbit==0 else "High"}-z octants · z={(63+126*zbit)*.398:.1f}µm',xlabel='x in acquired image (µm)',ylabel='y in acquired image (µm)')
    handles=[Line2D([0],[0],color=styles[n][0],ls=styles[n][1],lw=1.5,label=f'{n}³ ROI') for n in sizes];handles.extend([Patch(facecolor=N,label='AM'),Patch(facecolor=O,label='Reconstructed CBD'),Patch(facecolor='white',edgecolor='#999999',label='Assigned pore')]);fig.legend(handles=handles,loc='outside lower center',ncol=6,fontsize=9)
    save(fig,'CP22C_01_octant_sampling',f'Frozen eight-octant layout on original NMC5321-UNCAL omega0.01 mid-octant slices.Array order is z,y,x;physical spacing398nm. Nested ROIs are centered in each octant;largest{largest}³ cubes cover{p["largest_ROI_coverage_fraction"]*100:.1f}%of the acquired image. The blocks are one specimen,not eight independent electrodes,and separate reservoir-driven solves do not equal a full252³ solve. Source:DOE/NLR/ALLIANCE,[NLR library](https://www.nlr.gov/transportation/battery-microstructure-library-data);complete original notice retained in NLR_source_notice.txt.')
    fig,axs=plt.subplots(1,3,figsize=(12,4.7),sharey=True,layout='constrained')
    for ax,axis in zip(axs,directions):
        for block in BLOCKS:
            q=primary[(primary.axis==axis)&(primary.octant==block)].sort_values('size_vox');ax.plot(q.side_um,q.factor,'o-',lw=1.1,ms=4,color=COLOR[block],label=block)
        mean=primary[primary.axis==axis].groupby('side_um').factor.mean();ax.plot(mean.index,mean.values,'k--',lw=2,label='Descriptive block mean');ax.set(title=f'{axis} · '+('through thickness' if axis=='z' else 'in plane'),xlabel='Native ROI side (µm)',xticks=[v*.398 for v in sizes]);ax.grid(alpha=.15)
    axs[0].set_ylabel(r'$D_{\mathrm{eff},\alpha}/D_0$');fig.legend(handles=[Line2D([0],[0],marker='o',color=COLOR[b],lw=1,label=b) for b in BLOCKS]+[Line2D([0],[0],ls='--',color='black',label='Descriptive mean')],loc='outside lower center',ncol=5,fontsize=8)
    save(fig,'CP22C_02_transport_vs_ROI_size','Primary omega0.01/insulating-side responses for all eight fixed octant centers and three native sizes. Every block-direction largest-size comparison is tested individually against5%;a stable descriptive mean cannot replace those tests. The dashed mean is not a full-image homogenized coefficient. Numerically rejected/missing cases remain in result/acceptance tables and are not represented as valid lines. Original geometry:NLR1-UNCAL;results:per_ROI_transport_results.csv.')
    values=primary[primary.size_vox==largest];vmin=values.factor.min();vmax=values.factor.max();vmin=.0 if pd.isna(vmin) else vmin;vmax=1. if pd.isna(vmax) else vmax;cmap=LinearSegmentedColormap.from_list('UIUC_spatial',[N,'#F7F7F7',O]);cmap.set_bad('#DDDDDD');fig,axs=plt.subplots(1,3,figsize=(12,3.9),layout='constrained')
    for ax,axis in zip(axs,directions):
        lookup=values[values.axis==axis].set_index('octant').factor;arr=np.array([lookup.get(b,np.nan) for b in BLOCKS]).reshape(2,4);im=ax.imshow(np.ma.masked_invalid(arr),cmap=cmap,vmin=vmin,vmax=vmax,aspect='auto')
        for k,b in enumerate(BLOCKS):
            val=lookup.get(b,np.nan);relative=(val-vmin)/max(vmax-vmin,1e-15);ax.text(k%4,k//4,b+'\n'+(f'{val:.3f}' if np.isfinite(val) else 'not accepted'),ha='center',va='center',fontsize=9,color='white' if relative<.25 or relative>.85 else N)
        ax.set(title=f'{axis} · largest {largest}³ ROI',xticks=range(4),xticklabels=['y0 x0','y0 x1','y1 x0','y1 x1'],yticks=[0,1],yticklabels=['low z','high z']);ax.tick_params(length=0,labelsize=8)
    fig.colorbar(im,ax=axs,label=r'$D_{\mathrm{eff},\alpha}/D_0$',shrink=.85)
    save(fig,'CP22C_03_spatial_distribution',f'Largest-size primary responses arranged by spatial octant(low/high z rows,y/x columns). Colors share one scale across directions. The image-level location criterion requires(max−min)/max<=5%in every direction;each value belongs to one block of one source specimen,not an independent electrode. Gray/missing marks would indicate no accepted value. Size{largest}³;NLR omega0.01;insulating transverse faces.')
    cbd=pd.read_csv(OUT/'paired_CBD_reconstruction_comparison.csv');fig,axs=plt.subplots(1,3,figsize=(11.8,4.8),layout='constrained')
    for ax,axis in zip(axs,directions):
        q=cbd[(cbd.axis==axis)&cbd.both_numerically_accepted];vals=np.r_[q.f_w001_insulating,q.f_comparison];lo=max(0,float(vals.min())-.02) if len(vals) else 0;hi=float(vals.max())+.02 if len(vals) else 1;xx=np.linspace(lo,hi,100);ax.fill_between(xx,.95*xx,xx/.95,color='#E2E5E9',label='5% symmetric band');ax.plot(xx,xx,'--',color=G,lw=1)
        for _,r in q.iterrows():ax.scatter(r.f_w001_insulating,r.f_comparison,color=COLOR[r.octant],s=40)
        ax.set(xlim=(lo,hi),ylim=(lo,hi),aspect='equal',title=f'{axis} · same registered ROI',xlabel=r'$f_\alpha$ · ω = 0.01',ylabel=r'$f_\alpha$ · ω = 0.99');ax.grid(alpha=.1)
    fig.legend(handles=[Line2D([0],[0],marker='o',color=COLOR[b],ls='',label=b) for b in BLOCKS]+[Patch(facecolor='#E2E5E9',label='Within 5% symmetric difference')],loc='outside lower center',ncol=5,fontsize=8)
    save(fig,'CP22C_04_paired_CBD',f'Largest{largest}³ paired omega0.01/0.99 responses on identical registered AM skeletons. The diagonal is equal response;the band uses abs(a−b)/max(abs(a),abs(b))<=5%. Reconstructions vary both CBD/pore arrangement and slightly pore volume;the difference is not pure placement causation. No averaging of reconstructions or inferential confidence interval is used. Source:NLR paired computational CBD variants;paired_CBD_reconstruction_comparison.csv.')
    bc=pd.read_csv(OUT/'boundary_condition_sensitivity_summary.csv');fig,axs=plt.subplots(1,3,figsize=(12,4.4),sharey=True,layout='constrained')
    for ax,axis in zip(axs,directions):
        q=bc[bc.axis==axis].set_index('octant').reindex(BLOCKS);ax.bar(np.arange(8),100*q.symmetric_relative_difference,color=COLORS);ax.axhline(5,color=O,ls='--',lw=1.5);ax.set(title=f'{axis} · periodic versus insulating sides',xticks=range(8),xticklabels=BLOCKS,xlabel='Spatial block');ax.tick_params(axis='x',rotation=45,labelsize=8);ax.grid(axis='y',alpha=.15)
    axs[0].set_ylabel('Symmetric relative difference (%)')
    save(fig,'CP22C_05_boundary_sensitivity',f'Largest{largest}³ omega0.01 responses with unchanged normal reservoirs and paired insulating/periodic transverse faces. Bars show100*abs(f_periodic−f_insulating)/max(abs factors);the dashed5%line is the frozen robustness criterion. These are finite-domain side-boundary tests,not full-periodic homogenization. Signed changes and all numerical statuses are retained in the CSV;no physical BC is selected for favorable performance.')
    gates=pd.read_csv(OUT/'RVE_acceptance_gates.csv');labels=['A  Numerical acceptance','B  Individual size convergence','C  Spatial representativeness','D  Boundary robustness','E  CBD reconstruction robustness','F  Whole-coating physical coverage'];fig,ax=plt.subplots(figsize=(10.8,4.8),layout='constrained');idx=np.arange(6);passed=gates.checks-gates.failed;fraction=passed/gates.checks;ax.barh(idx,fraction,color=[N if bool(x) else O for x in gates.passed],height=.6);ax.set(yticks=idx,yticklabels=labels,xlim=(0,1.24),xticks=[0,.25,.5,.75,1],xlabel='Fraction of pre-registered checks passing · all checks must pass');ax.invert_yaxis();ax.grid(axis='x',alpha=.15)
    for i,(a,n,ok) in enumerate(zip(passed,gates.checks,gates.passed)):ax.text(fraction.iloc[i]+.025,i,f'{a}/{n}  '+('PASS' if ok else 'NOT MET'),va='center',fontsize=9,color=N)
    ax.set_title(s['decision'].replace(' — ',':\n'),loc='left',fontsize=14,pad=12)
    save(fig,'CP22C_06_RVE_acceptance_dashboard','Pre-registered gates are separate evidence levels. Bar fractions count checks,not specimens,confidence or an aggregate quality score. Failure of any required size/location criterion prevents geometric RVE promotion;BC/CBD failures require conditional responses. Whole-coating coverage is an additional physical requirement and does not follow from successful internal geometry sampling. Thresholds/results:RVE_protocol_v1.json and RVE_acceptance_gates.csv.')
    print('Created six PNG/SVG scientific figures with captions')
if __name__=='__main__':main()
