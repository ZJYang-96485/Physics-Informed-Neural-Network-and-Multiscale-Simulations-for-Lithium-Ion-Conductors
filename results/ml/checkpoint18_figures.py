"""Reproducible UIUC-colored preparation figures, without model fitting.

Vector PDF/SVG and 300-dpi PNG are exported at a fixed report-friendly width.
The PDF artifact-creation marker is a one-time authoring step, not repeated by
this reproducible numerical script. KMC plots require complete planned replicas.
"""
import argparse,json,os,sys
from pathlib import Path
import numpy as np
import pandas as pd
os.environ.setdefault('MPLCONFIGDIR','/tmp/checkpoint18_matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap
from scipy.stats import t as student_t
from pymatgen.core import Structure

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';OUT=R/'figures/checkpoint18'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
NAVY='#13294B';ORANGE='#FF5F05';GRAY='#8292A5';LIGHT='#DDE3EA'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,
 'axes.titlesize':9,'axes.titleweight':'bold','axes.edgecolor':NAVY,'axes.labelcolor':NAVY,
 'xtick.color':NAVY,'ytick.color':NAVY,'text.color':NAVY,'axes.spines.top':False,
 'axes.spines.right':False,'axes.linewidth':.7,'xtick.labelsize':7,'ytick.labelsize':7,
 'legend.fontsize':7,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none'})


def export(fig,name,caption):
    OUT.mkdir(parents=True,exist_ok=True)
    for extension in ['pdf','png','svg']:
        fig.savefig(OUT/f'{name}.{extension}',dpi=300,facecolor='white')
    (OUT/f'{name}_caption.md').write_text(caption+'\n')
    plt.close(fig)


def source_integrity():
    x=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    affected=x.minimum_is_internal
    fig,axes=plt.subplots(1,2,figsize=(6.75,3.45))
    fig.subplots_adjust(left=.095,right=.98,bottom=.20,top=.79,wspace=.38)
    ax=axes[0];maximum=float(x.original_indexed_barrier_eV.max())*1.04
    ax.plot([0,maximum],[0,maximum],color=GRAY,lw=.8,ls='--',zorder=0)
    for selected,color,label in [(~affected,NAVY,'Endpoint is minimum'),(affected,ORANGE,'Lower internal image')]:
        ax.scatter(x.loc[selected,'original_indexed_barrier_eV'],x.loc[selected,'lower_endpoint_discrete_barrier_eV'],
                   s=10,color=color,alpha=.65,linewidths=0,label=label,rasterized=False)
    ax.set(xlabel='Original indexed barrier (eV)',ylabel='Maximum − lower endpoint (eV)',
           xlim=(0,maximum),ylim=(0,maximum))
    ax.legend(frameon=False,loc='upper left',handlelength=1,handletextpad=.4)
    ax.set_title('(a) Endpoint and source conventions',loc='left',pad=9)
    ax=axes[1];depth=x.loc[affected,'original_minus_lower_endpoint_barrier_eV']
    ax.hist(depth,bins=np.linspace(0,np.ceil(depth.max()*10)/10,25),color=ORANGE,edgecolor='white',linewidth=.4)
    ax.set(xlabel='Internal minimum below both endpoints (eV)',ylabel='Migration paths')
    ax.set_title('(b) The 262 explained differences',loc='left',pad=9)
    ax.text(.97,.96,f'n = {len(depth):,}\nMedian = {depth.median():.3f} eV',transform=ax.transAxes,ha='right',va='top',fontsize=7)
    fig.suptitle('LiTraj indexed labels use the full image-energy range',x=.095,ha='left',y=.98,fontsize=11,fontweight='bold')
    fig.text(.095,.885,'All 1,681 indexed values reproduce max(E) − min(E); original labels are preserved.',fontsize=8)
    fig.text(.095,.055,'Discrete image maxima are not automatically converged saddles. Internal basins require mechanism review.',fontsize=7)
    export(fig,'checkpoint18_01_barrier_reconciliation',
        'LiTraj source-label audit. (a) Indexed energy ranges versus barriers referenced to the lower endpoint; orange paths have an internal image below both endpoints. '
        '(b) Depth of those internal minima. All 1,681 source labels equal max(all image energies)−min(all image energies) within 1e−8 eV. '
        'The 262 records are retained. These are archived discrete-image diagnostics, not validated transition-state rates. Source: pinned official LiTraj utility and frozen DFT archive; DOI 10.1038/s41524-025-01571-z.')


def clipped_segment(a,b,lower=0.,upper=1.):
    delta=b-a;t0=0.;t1=1.
    for axis in range(len(a)):
        if abs(delta[axis])<1e-14:
            if a[axis]<lower or a[axis]>upper:return None
        else:
            x,y=sorted([(lower-a[axis])/delta[axis],(upper-a[axis])/delta[axis]])
            t0=max(t0,x);t1=min(t1,y)
            if t1<t0:return None
    return a+t0*delta,a+t1*delta


def candidate_networks():
    parents={mid:Structure.from_dict(s) for mid,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    registry=pd.read_csv(R/'checkpoint18_complete_network_registry.csv')
    fig=plt.figure(figsize=(6.75,4.5));left=fig.add_axes([.10,.26,.30,.55]);right=fig.add_axes([.49,.23,.48,.60],projection='3d')
    for mid,ax,dimensions in [('mp-559240',left,(0,2)),('mp-1199122',right,None)]:
        structure=parents[mid];mobile=[i for i,s in enumerate(structure) if s.specie.symbol=='Li'];f=structure.frac_coords[mobile]
        selected=registry[(registry.material_id==mid)&(registry.cutoff_A==4.)]
        lengths=np.array(structure.lattice.abc)
        for row in selected.itertuples(index=False):
            e=(int(row.source_Li_index),int(row.target_Li_index),(int(row.periodic_a),int(row.periodic_b),int(row.periodic_c)))
            reverse=(e[1],e[0],tuple(-v for v in e[2]))
            if e>reverse:continue
            start=f[e[0]];end=f[e[1]]+e[2]
            color=NAVY if row.DFT_path_available else ORANGE
            style='-' if row.DFT_path_available else '--'
            for image in np.ndindex((3,3,3)):
                shift=np.array(image)-1
                if dimensions is not None and shift[1]!=0:continue
                segment=clipped_segment(start+shift,end+shift)
                if segment is None:continue
                points=np.array(segment)
                if dimensions is None:
                    cart=points@structure.lattice.matrix
                    ax.plot(*cart.T,color=color,lw=.7,ls=style,alpha=.7)
                else:
                    ax.plot(points[:,0]*lengths[0],points[:,2]*lengths[2],color=color,lw=1.,ls=style,alpha=.8)
        if dimensions is not None:
            ax.scatter(f[:,0]*lengths[0],f[:,2]*lengths[2],s=24,color=NAVY,edgecolor='white',linewidth=.5,zorder=4)
            ax.set(xlabel='Parent a coordinate (Å)',ylabel='Parent c coordinate (Å)',xlim=(0,lengths[0]),ylim=(0,lengths[2]))
            ax.set_aspect('equal');ax.spines[['top','right']].set_visible(True)
        else:
            cart=f@structure.lattice.matrix;ax.scatter(*cart.T,s=12,color=NAVY,edgecolor='white',linewidth=.3,depthshade=False)
            ax.set(xlabel='x (Å)',ylabel='y (Å)',zlabel='z (Å)',xlim=(0,lengths[0]),ylim=(0,lengths[1]),zlim=(0,lengths[2]))
            ax.view_init(elev=23,azim=-52);ax.set_box_aspect(lengths)
            ax.tick_params(labelsize=6,pad=0);ax.xaxis.labelpad=0;ax.yaxis.labelpad=0;ax.zaxis.labelpad=0
            ax.grid(False)
            for axis in [ax.xaxis,ax.yaxis,ax.zaxis]:axis.pane.fill=False
    fig.suptitle('Periodic candidate graphs and archived hop coverage',x=.07,ha='left',y=.985,fontsize=11,fontweight='bold')
    fig.text(.07,.91,'(a) Cathode preparation pilot',fontsize=9,fontweight='bold')
    fig.text(.07,.862,'Pmn2₁ Li₂MnSiO₄ · 2 of 3 hop types at 4 Å',fontsize=7.5)
    fig.text(.51,.91,'(b) Non-cathode methodology backup',fontsize=9,fontweight='bold')
    fig.text(.51,.862,'Pa–3 Li₂CaSi₂N₄ · 2 of 2 hop types at 4 Å',fontsize=7.5)
    handles=[Line2D([0],[0],color=NAVY,lw=1.4,label='Archived source path in parent symmetry orbit'),
             Line2D([0],[0],color=ORANGE,lw=1.4,ls='--',label='Missing source path')]
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.065,.065),frameon=False,ncol=1,fontsize=7)
    fig.text(.07,.035,'MP-derived parent geometry. Distance cutoffs and source coverage do not establish a complete kinetic network.',fontsize=7)
    export(fig,'checkpoint18_02_periodic_candidate_networks',
        'Cutoff-defined periodic parent candidate graphs at 4 Å. (a) Verified experimental Pmn21 Li2MnSiO4 prototype, projected onto parent a–c; two of three parent-symmetry hop orbits have source DFT trajectories. '
        '(b) Pa-3 Li2CaSi2N4 is explicitly a non-cathode methodology backup, with both short-hop orbits archived. '
        'Segments are clipped at periodic unit-cell boundaries. Coverage means an original source path exists in a parent-symmetry orbit; it does not transfer a validated rate to every edge. '
        'Larger cutoffs introduce additional uncalculated mechanisms. No attempt frequencies or material mobilities are available.')


def feature_readiness():
    x=pd.read_csv(R/'checkpoint18_dft_structure_candidate_features.csv')
    data=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv').drop_duplicates('material_id').set_index('material_id')
    fig,axes=plt.subplots(1,2,figsize=(6.75,3.6),gridspec_kw={'width_ratios':[1.05,1.]})
    fig.subplots_adjust(left=.09,right=.98,bottom=.22,top=.78,wspace=.38)
    ax=axes[0];mask=x.f_nearest_anion_distance_mean_A.notna()
    ax.scatter(x.loc[mask,'f_volume_per_atom_A3'],x.loc[mask,'f_nearest_anion_distance_mean_A'],s=9,color=NAVY,alpha=.35,linewidths=0)
    for mid,label in [('mp-559240','Li₂MnSiO₄'),('mp-1199122','Li₂CaSi₂N₄')]:
        row=x[x.material_id==mid].iloc[0];a=row.f_volume_per_atom_A3;b=row.f_nearest_anion_distance_mean_A
        ax.scatter([a],[b],s=38,facecolor=ORANGE,edgecolor='white',linewidth=.6,zorder=5)
        offset=(9,-17) if mid=='mp-559240' else (9,10)
        ax.annotate(label,(a,b),xytext=offset,textcoords='offset points',fontsize=7,
                    arrowprops=dict(arrowstyle='-',lw=.6,color=NAVY))
    ax.set(xlabel='Fixed-cell volume per atom (Å³)',ylabel='Mean nearest Li–anion distance (Å)')
    ax.set_title('(a) DFT endpoint geometry',loc='left',pad=9)
    ax.text(.97,.97,f'{int(mask.sum())} / {len(x)} configurations',transform=ax.transAxes,ha='right',va='top',fontsize=7)
    ax=axes[1];mids=['mp-559240','mp-1199122','mp-2878']
    variables=['f_mobile_atom_fraction','f_volume_per_atom_A3','f_nearest_anion_distance_mean_A','f_network_dimension_DFT_aligned','target_log10_mobility_cm2_Vs']
    matrix=np.array([[pd.notna(data.loc[mid,v]) for v in variables] for mid in mids],int)
    ax.imshow(matrix,cmap=ListedColormap([ORANGE,NAVY]),vmin=0,vmax=1,aspect='auto')
    ax.set_yticks(range(3),['Li₂MnSiO₄','Li₂CaSi₂N₄','γ-Li₃PO₄'],fontsize=7)
    ax.set_xticks(range(5),['Comp.','Global','Local','Network','Mobility'],fontsize=7)
    for i in range(3):
        for j in range(5):ax.text(j,i,'✓' if matrix[i,j] else '—',ha='center',va='center',color='white',fontsize=10)
    ax.tick_params(length=0);ax.spines[:].set_visible(False)
    ax.set_title('(b) Example input and target status',loc='left',pad=9)
    fig.suptitle('Extracted structures are not yet a mobility training dataset',x=.09,ha='left',y=.98,fontsize=11,fontweight='bold')
    fig.text(.09,.88,'867 source configurations; 21 planned pilot conditions; 0 valid material mobility labels.',fontsize=8)
    fig.text(.09,.055,'Navy: representative variable extracted. Orange: missing. Network inputs require complete DFT-aligned site geometry.',fontsize=7)
    export(fig,'checkpoint18_04_feature_and_target_readiness',
        'Preparation-state visualization. (a) Target-independent structural descriptors from the deterministic first archived DFT endpoint for each material. '
        'These geometries inherit the fixed MP cell and still require endpoint stability/protocol acceptance. The element-based anion proxy is declared in the registry. '
        '(b) Availability of one representative variable from each illustrated block for three pilot/alternative phases; this does not certify every feature in a block. '
        'Strict DFT-aligned complete-site graph descriptors and real charge-mobility targets remain missing. Repeated planned temperatures are not independent materials.')


def kmc_verification():
    first=pd.read_csv(R/'checkpoint18_kmc_validation_diagnostics.csv')
    confirm=pd.read_csv(R/'checkpoint18_kmc_confirmation_validation_diagnostics.csv')
    raw_first=pd.read_csv(R/'checkpoint18_kmc_extended_replicas.csv')
    raw_confirm=pd.read_csv(R/'checkpoint18_kmc_confirmation_replicas.csv')
    if not first.study_complete.all() or not confirm.study_complete.all():
        raise ValueError('Do not export a final KMC figure from a partial study')
    if len(raw_first[['case','seed']].drop_duplicates())!=344 or len(raw_confirm[['case','seed']].drop_duplicates())!=576:
        raise ValueError('Prespecified independent-replica counts are incomplete')
    fig,axes=plt.subplots(2,2,figsize=(6.75,5.8))
    fig.subplots_adjust(left=.105,right=.98,bottom=.18,top=.83,wspace=.40,hspace=.65)
    ax=axes[0,0];ring_colors=[NAVY,ORANGE,GRAY,NAVY];markers=['o','s','D','^']
    for M,color,marker in zip([4,8,12,16],ring_colors,markers):
        g=first[(first.case==f'ring{M}_one_vacancy')&(first.axis=='x')].sort_values('block_duration_s')
        y=g.charge_ratio_to_exact.to_numpy();lo=(g.Dcharge_95CI_lower_m2_s/g.Dcharge_theory_m2_s).to_numpy()
        hi=(g.Dcharge_95CI_upper_m2_s/g.Dcharge_theory_m2_s).to_numpy()
        ax.errorbar(g.block_duration_s,y,yerr=np.vstack([y-lo,hi-y]),color=color,marker=marker,
            ms=3,lw=.75,capsize=1.5,ls=':' if M==16 else '-',label=f'M={M}')
    ax.axhline(1.,color=GRAY,ls='--',lw=.7,zorder=0);ax.set_xscale('log')
    ax.set(xlabel='Block duration (synthetic s)',ylabel='Collective D / exact D')
    ax.set_title('(a) Physical-time block sensitivity',loc='left',pad=8)
    ax.legend(frameon=False,ncol=2,fontsize=6,handlelength=1.1,columnspacing=.6,loc='lower left')
    ax=axes[0,1];g=first[(first.case.str.startswith('ring'))&(first.axis=='x')&(first.blocks==100)].sort_values('total_sites')
    y=g.Haven_ratio_of_means.to_numpy();lo=g.Haven_paired_bootstrap_95CI_lower.to_numpy();hi=g.Haven_paired_bootstrap_95CI_upper.to_numpy()
    xx=np.linspace(4,16,200);ax.plot(xx,1/(xx-1),color=GRAY,lw=.9,label='Exact 1/(M−1)')
    ax.errorbar(g.total_sites,y,yerr=np.vstack([y-lo,hi-y]),color=ORANGE,marker='o',ms=4,ls='none',capsize=2,label='32 seeds per ring')
    ax.set(xlabel='Ring site count M',ylabel='Haven ratio, Dtracer / Dcharge',xticks=[4,8,12,16])
    ax.set_title('(b) Correlations survive exclusion',loc='left',pad=8)
    ax.legend(frameon=False,fontsize=6,loc='upper right',handlelength=1.4)
    ax=axes[1,0]
    for L,color in zip([3,4,5],[NAVY,ORANGE,GRAY]):
        for raw,fresh in [(raw_first,False),(raw_confirm,True)]:
            points=[]
            for case,group in raw[(raw.blocks==100)&raw.case.str.startswith(f'cubic{L}_')].groupby('case'):
                values=group[['charge_00','charge_11','charge_22']].sum(axis=1)/3
                expected=float(group.iloc[0][['exact_charge_0','exact_charge_1','exact_charge_2']].sum()/3)
                ratio=values/expected;mean=float(ratio.mean());width=float(student_t.ppf(.975,len(ratio)-1)*ratio.std(ddof=1)/np.sqrt(len(ratio)))
                x=float((group.iloc[0].site_count-group.iloc[0].ion_count)/group.iloc[0].site_count)
                points.append((x,mean,width))
            points=np.array(sorted(points));ax.errorbar(points[:,0],points[:,1],yerr=points[:,2],color=color,
                marker='^' if fresh else 'o',mfc=color if fresh else 'white',mec=color,ms=3.5,
                ls='-' if fresh else 'none',lw=.7,capsize=1.5,label=f'L={L}' if fresh else None)
    ax.axhline(1.,color=GRAY,ls='--',lw=.7,zorder=0);ax.set_xscale('log')
    ax.set(xlabel='Vacancy fraction',ylabel='Trace(Dcharge) / exact trace',ylim=(.90,1.12))
    ax.set_title('(c) Fresh-seed 3D confirmation',loc='left',pad=8)
    ax.legend(frameon=False,ncol=3,fontsize=6,loc='upper left',handlelength=.9,columnspacing=.55)
    ax=axes[1,1]
    for axis,color,marker in zip('xyz',[NAVY,ORANGE,GRAY],['o','s','D']):
        g=confirm[(confirm.vacancy_count==1)&(confirm.blocks==100)&(confirm.axis==axis)].sort_values('total_sites')
        L=np.rint(g.total_sites.to_numpy()**(1/3)).astype(int)
        y=g.Haven_ratio_of_means.to_numpy();lo=g.Haven_paired_bootstrap_95CI_lower.to_numpy();hi=g.Haven_paired_bootstrap_95CI_upper.to_numpy()
        ax.plot(L,g.independent_exact_Haven,color=color,lw=.9,ls='--')
        ax.errorbar(L,y,yerr=np.vstack([y-lo,hi-y]),color=color,marker=marker,ms=3.5,ls='none',capsize=2,label=axis)
    ax.set(xlabel='Cubic side length L (sites)',ylabel='Directional Haven ratio',xticks=[3,4,5],ylim=(.42,.98))
    ax.set_title('(d) Independent tracer reference',loc='left',pad=8)
    ax.legend(frameon=False,ncol=3,fontsize=6,loc='upper right',handlelength=.8,columnspacing=.6)
    fig.suptitle('Synthetic transport verification',x=.105,ha='left',y=.985,fontsize=11,fontweight='bold')
    fig.text(.105,.93,'Exclusion-process benchmarks only; no material mobility labels are generated.',fontsize=8)
    handles=[Line2D([0],[0],color=NAVY,marker='o',mfc='white',ls='none',label='Initial 3D: 24 seeds / case'),
             Line2D([0],[0],color=NAVY,marker='^',ls='none',label='Confirmation: 64 fresh seeds / case')]
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.09,.068),ncol=2,frameon=False,fontsize=7,handlelength=1,columnspacing=1.4)
    fig.text(.105,.028,'Initial: 344 independent seeds. Confirmation: 576 fresh seeds. Replays add no samples.',fontsize=7)
    export(fig,'checkpoint18_03_synthetic_kmc_validation',
        'Synthetic numerical validation, never real-material predictions. (a) One-vacancy rings: collective diffusion normalized to the finite-canonical exact result, '
        'with nominal 95% Student-t intervals across 32 independent seeds for each blocking. Different blockings of one trajectory are correlated diagnostics. '
        '(b) Primary 100-block ring Haven ratios with 2,000 paired-seed bootstrap intervals and exact 1/(M−1) ion-order result. '
        '(c) Trace of the 3D collective tensor, normalized to its exact trace; hollow markers are the initial 24 seeds/case and filled triangles are a prespecified independent 64-seed confirmation across all nine 3D cases. '
        'The trace statistic does not replace the preserved individual-axis diagnostics: initial 100-block coverage is 27/31 and confirmation 25/27, not a simultaneous 95% guarantee. '
        '(d) One-vacancy directional Haven ratios from the confirmation, compared with the independent finite-cell relative-vacancy Poisson reference (dashed) at matching anisotropic rates of 1, 2 and 4 s⁻¹. '
        'The separate exact finite-time audit bounds primary tracer block bias below 0.15% and finds direct tracer estimates within 0.36% of the finite-time reference; the noisy collective denominator contributes most visible Haven-ratio variation. '
        'All observation horizons were fixed in physical time. These homogeneous benchmarks use the preserved original CP18 clock; a separately documented heterogeneous trapping failure motivates the compensated-clock v2 validation, which is not plotted here.')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--include-kmc',action='store_true');args=ap.parse_args();verify()
    source_integrity();candidate_networks();feature_readiness()
    if args.include_kmc:kmc_verification()
    verify();print('Exported source, candidate-network, feature-readiness'+(' and complete homogeneous KMC' if args.include_kmc else '')+' figures')


if __name__=='__main__':main()
