"""UIUC scientific figures from saved results;does not rerun transport solves."""
import sys,os,json
from pathlib import Path
sys.dont_write_bytecode=True
from preflight import OUT,A,verify,log
os.environ['MPLCONFIGDIR']=str(OUT/'runtime/matplotlib')
import numpy as np,pandas as pd,matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,BoundaryNorm,LinearSegmentedColormap
from matplotlib.patches import Patch,FancyBboxPatch,FancyArrowPatch
from PIL import Image
N,O,G='#13294B','#E84A27','#737B86'
FIG=OUT/'figures'

def save(fig,name,caption):
    fig.savefig(FIG/(name+'.png'),dpi=240);fig.savefig(FIG/(name+'.svg'));(FIG/(name+'_caption.md')).write_text(caption+'\n');plt.close(fig)

def main():
    verify();FIG.mkdir(exist_ok=True);plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titleweight':'semibold','axes.labelcolor':N,'text.color':N,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False,'svg.fonttype':'none'})
    d=pd.read_csv(OUT/'pore_transport_results.csv');base=d[(d.volume=='three_phase_w001')&(d.purpose=='ROI_size')&(d.native_ROI_vox==96)].set_index('axis');axes_order=['z','y','x'];axislabels=['z · through thickness','y · in plane','x · in plane']
    fig,axs=plt.subplots(1,3,figsize=(12,4.4),layout='constrained')
    for ax,path,title in zip(axs[:2],[A/'sources/nmc-1-uncal-withcbd-w001-binarized.tif',OUT/'sources/nmc-1-uncal-withcbd-w099-binarized.tif'],['a  CBD reconstruction ω = 0.01','b  CBD reconstruction ω = 0.99']):
        with Image.open(path) as im:im.seek(im.n_frames//2);a=np.asarray(im)
        ax.imshow(a,origin='lower',extent=[0,a.shape[1]*.398,0,a.shape[0]*.398],interpolation='nearest',cmap=ListedColormap(['white',N,O]),norm=BoundaryNorm([-.5,.5,1.5,2.5],3));ax.set(title=title,xlabel='x (µm)',ylabel='y (µm)')
    a=np.load(OUT/'primary_z_concentration_slice.npz');u=a['concentration'];cmap=LinearSegmentedColormap.from_list('UIUC_u',[N,'#F5F5F5',O]);cmap.set_bad('#D9DDE2');m=axs[2].imshow(np.ma.masked_invalid(u),origin='lower',extent=[0,u.shape[1]*.398,0,u.shape[0]*.398],cmap=cmap,vmin=0,vmax=1,interpolation='nearest');axs[2].set(title='c  Normalized pore concentration',xlabel='x in ROI (µm)',ylabel='z in ROI (µm)');fig.colorbar(m,ax=axs[2],label='Normalized u (1)',shrink=.78)
    fig.legend(handles=[Patch(facecolor=N,label='Active material (a,b)'),Patch(facecolor=O,label='Reconstructed CBD (a,b)'),Patch(facecolor='white',edgecolor='#AAAAAA',label='Pore (a,b)')],loc='outside lower center',ncol=3)
    save(fig,'CP22B_01_geometry_and_field','Panels a,b:central x-y sections of registered NLR1-UNCAL reconstructed-CBD volumes;the AM masks are bitwise identical. Panelc:independently computed x-z midplane of normalized concentration on the central96³ omega0.01 pore ROI,with z-face reservoirs and insulating side faces. Gray indicates excluded/nonspanning flux cells;u is not an operating salt concentration. Native voxel398nm;different panelc extent/view is explicit. These are reconstructed geometry and a conditional calculation,not measured conductivity. Credit DOE/NLR/ALLIANCE;complete notice in sources/. [Original source](https://www.nlr.gov/transportation/battery-microstructure-library-data).')
    fig,axs=plt.subplots(1,2,figsize=(11.8,4.5),layout='constrained');x=np.arange(3);width=.24
    sources=[(base,'ω = 0.01, CBD blocked',N),(d[d.purpose=='paired_CBD_reconstruction'].set_index('axis'),'ω = 0.99, CBD blocked',O),(d[d.purpose=='CBD_accessibility_assumption'].set_index('axis'),'ω = 0.01, CBD pore-like','#A8AFB8')]
    for k,(frame,label,color) in enumerate(sources):
        vals=[frame.loc[a,'factor'] for a in axes_order];axs[0].bar(x+(k-1)*width,vals,width,label=label,color=color)
    axs[0].set(title='a  Same-domain CBD sensitivity',xticks=x,xticklabels=axislabels,ylabel=r'$D_{\mathrm{eff},\alpha}/D_0$',ylim=(0,.48));axs[0].legend(loc='upper left',fontsize=8)
    per=d[(d.volume=='three_phase_w001')&(d.purpose=='boundary_condition')].set_index('axis')
    for frame,label,color,marker in [(base,'Insulating side faces',N,'o'),(per,'Periodic side faces',O,'s')]:axs[1].plot(x,[frame.loc[a,'factor'] for a in axes_order],marker=marker,color=color,label=label,lw=1.8)
    axs[1].set(title='b  Side-boundary sensitivity',xticks=x,xticklabels=axislabels,ylabel=r'$D_{\mathrm{eff},\alpha}/D_0$',ylim=(0,.48));axs[1].legend(loc='upper left',fontsize=9)
    for ax in axs:ax.grid(axis='y',alpha=.15);ax.tick_params(axis='x',labelsize=9)
    save(fig,'CP22B_02_CBD_and_BC_sensitivity','Central96³ NLR3-phase ROI,38.208µm per side. The omega variants share an identical AM skeleton but differ in pore/CBD reconstruction and slightly in pore volume. Pore-like CBD uses the conditional coefficient D_CBD/D0=1 versus primary0;neither is a measured permeability. Normal reservoirs are fixed;side BC varies. No causal binary-versus-three-phase crop subtraction or absolute material coefficient is implied. Source geometry:[NLR](https://www.nlr.gov/transportation/battery-microstructure-library-data);calculations:pore_transport_results.csv.')
    fig,axs=plt.subplots(1,3,figsize=(12,4.3),layout='constrained');colors={'z':N,'y':O,'x':G}
    for axis in axes_order:
        vals=d[(d.volume=='three_phase_w001')&(d.axis==axis)&(d.purpose=='ROI_size')].sort_values('native_ROI_vox');axs[0].plot(vals.physical_ROI_um,vals.factor,'o-',color=colors[axis],label=axis)
        vals=d[(d.volume=='three_phase_w001')&(d.axis==axis)&(d.purpose=='numerical_grid_refinement')].sort_values('numerical_refinement');axs[2].plot(vals.numerical_refinement,vals.factor,'o-',color=colors[axis],label=axis)
    axs[0].set(title='a  Native ROI size · ω = 0.01',xlabel='ROI side (µm)',ylabel=r'$D_{\mathrm{eff},\alpha}/D_0$');axs[0].legend(title='Direction',fontsize=8,title_fontsize=9)
    for off,volume,color,label in [(-.09,'binary_combined',G,'Binary combined accessibility'),(.09,'three_phase_w001',N,'Three-phase pore, ω = 0.01')]:
        central=[];lower=[];upper=[]
        for axis in axes_order:
            a=d[(d.volume==volume)&(d.axis==axis)&(d.native_ROI_vox==72)&(d.purpose.isin(['ROI_size','ROI_location']))];v=a[a.purpose=='ROI_size'].factor.iloc[0];central.append(v);lower.append(v-a.factor.min());upper.append(a.factor.max()-v)
        axs[1].errorbar(x+off,central,yerr=[lower,upper],fmt='o',capsize=4,color=color,label=label)
    axs[1].set(title='b  Three fixed ROI locations',xticks=x,xticklabels=['z','y','x'],xlabel='Direction · 72³ native voxels',ylabel=r'$D_{\mathrm{eff},\alpha}/D_0$');axs[1].legend(loc='upper center',bbox_to_anchor=(.5,-.18),fontsize=8)
    axs[2].set(title='c  Local numerical subdivision',xlabel='Subdivisions per source voxel',ylabel=r'$D_{\mathrm{eff},\alpha}/D_0$',xticks=[1,2,3]);axs[2].legend(title='Direction',fontsize=8,title_fontsize=9)
    for ax in axs:ax.grid(alpha=.15)
    save(fig,'CP22B_03_sampling_and_grid','Size/location tests do not establish an RVE:nine of12 prespecified5% checks fail. Panelb ranges span three deterministic72³ locations;they are not confidence intervals,and the binary/three-phase crops are independent. Panelc subdivides the same32³ physical staircase geometry into1×,2×,3× numerical grids;it tests discretization on that small domain,not new physical resolution or full-volume convergence. Source:NLR1-UNCAL;settings in physics_protocol_v1.json;all values and failed gates retained in CSVs.')
    fig,ax=plt.subplots(figsize=(11.5,5.5),layout='constrained');ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off');boxes={
      'atomic':(.025,.72,.26,.22,'Atomic kinetic network','Geometry audited\nAccepted rates: 0\nMaterial mobility blocked',False),
      'grain':(.37,.72,.26,.22,'Grain and particle','Rotation tests pass\nMaterial tensors, R, GB missing\nReal-particle result blocked',False),
      'PFM':(.715,.72,.26,.22,'Phase-field interface','Equations and units specified\nMaterial parameters missing\nNo solver executed',False),
      'pore':(.37,.23,.26,.24,'Electrode pore operator','Finite-ROI factors calculated\nCBD/BC sensitivity quantified\nRVE criterion failed',True),
      'performance':(.715,.23,.26,.24,'Electrode performance','Needs electrolyte properties,\nsolid response and kinetics\nNo rate/capacity prediction',False),
    }
    for key,(x0,y0,w,h,title,body,calc) in boxes.items():
        ax.add_patch(FancyBboxPatch((x0,y0),w,h,boxstyle='round,pad=.008,rounding_size=.015',facecolor=N if calc else '#F7F8FA',edgecolor=N if calc else O,linewidth=1.6));color='white' if calc else N
        ax.text(x0+w/2,y0+h-.042,title,ha='center',va='center',weight='bold',fontsize=10,color=color);ax.text(x0+w/2,y0+.08,body,ha='center',va='center',fontsize=9,linespacing=1.55,color=color)
    def arrow(a,b,label,xy):ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=14,color=G,lw=1.4));ax.text(*xy,label,ha='center',va='center',fontsize=8,color=G,bbox={'facecolor':'white','edgecolor':'none','pad':1})
    arrow((.297,.83),(.358,.83),'rates\nto tensor',(.328,.90));arrow((.642,.83),(.703,.83),'typed\ntransport',(.673,.90));arrow((.845,.705),(.845,.485),'phase and\ngeometry',(.92,.595));arrow((.642,.35),(.703,.35),'pore\nfactor',(.673,.43));arrow((.50,.705),(.76,.485),'solid response',(.60,.62))
    ax.text(.025,.53,'Arrows specify required interfaces.\nThey do not establish matched specimens.\n\nNo joined ML population.\nNo material D or conductivity invented.',fontsize=10,va='top',linespacing=1.6,color=N);ax.set_title('Multiscale contracts and current evidence',loc='left',fontsize=15,pad=12)
    save(fig,'CP22B_04_scale_coupling_map','Formal interfaces,not verified experimental cross-scale tuples. Blue identifies the computed finite-ROI pore operator;its RVE gate fails. Other boxes show missing real-material inputs despite validated mathematical tools/specifications. NLR NMC532,Li2MnSiO4 atomic paths and NMC811 EBSD are not joined as matched materials. Full input/output units,assumptions,validation,uncertainty and missing data are in scale_coupling_contract_v1.csv.')
    log('figures_created',PNG=4,SVG=4,source_attribution=True);print('Created four PNG/SVG figures and captions')
if __name__=='__main__':main()
