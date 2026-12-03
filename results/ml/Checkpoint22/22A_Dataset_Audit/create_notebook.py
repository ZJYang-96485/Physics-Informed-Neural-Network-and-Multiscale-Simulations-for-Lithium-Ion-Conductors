"""Create a concise,source-linked CP22A audit notebook; no old notebooks edited."""
from pathlib import Path
import platform
import nbformat as n
OUT=Path(__file__).resolve().parent

def main():
    md=n.v4.new_markdown_cell;code=n.v4.new_code_cell
    cells=[
      md('''# Checkpoint22A · Multiscale cathode data audit

**Outcome:** useful atomic-scale supervision and electrode geometry; **no verified atomic→particle→electrode transport tuple**. Proceed to a bounded physics-feasibility handoff, with integrated multiscale ML on hold.

This notebook documents the repository inspection,source verification,representative files,relational schema,quality findings and validation requirements. No models or physical simulations are run. All previous checkpoints and notebooks are preserved. UIUC navy/orange are used for figures.

[Executive report](Checkpoint22A_Executive_Report.md) · [Source review](Checkpoint22A_Microstructure_Dataset_Review.md) · [Decision and next-stage requirements](Checkpoint22A_Go_NoGo_Decision.md)'''),
      code('''from pathlib import Path
import os,json,sqlite3
import pandas as pd
from IPython.display import display,Markdown
AUDIT=Path.cwd()
if not (AUDIT/'audit_summary.json').exists():
    AUDIT=AUDIT/'results/ml/Checkpoint22/22A_Dataset_Audit'
assert (AUDIT/'audit_summary.json').is_file()
os.environ['MPLCONFIGDIR']=str(AUDIT/'runtime/matplotlib')
summary=json.loads((AUDIT/'audit_summary.json').read_text())
display(pd.DataFrame({
    'Evidence':['LiTraj paths','LiTraj coordinate groups','Current cathode paths','Strict cathode components','Experimental inventory','Verified structure-training controls','New atomic-to-image links','New mobility targets'],
    'Count':[summary[k] for k in ['LiTraj_paths','LiTraj_coordinate_groups','current_cathode_paths','cathode_strict_components','experimental_inventory','experimental_verified_structure_training','new_verified_atomic_to_microstructure_links','new_material_mobility_targets']]
}))'''),
      md('''## 1 · What already exists

LiTraj has1,681 Li-only paths on867 IDs/826 coordinate blocking groups. Its original label is the **range of the sampled DFT energy profile**, not universally a directional activation barrier;262 profiles have internal minima. Paired BVSE profiles and the separateBVSE122k labels stay distinct.

The historical71/284 cathode/ion-path tables are preserved. The current gated61-path cathode cohort has28Li/33Na and only4 conservative framework/paper dependency components. OBELiX/Caltech/Laskowski contribute906 inventory rows, but only159 verified structure-training pairs; these are solid-electrolyte controls, not cathode transport labels. CP17–18 supplies tested physics tooling and zero qualified material-mobility labels.

See [dataset inventory](Checkpoint22A_Dataset_Inventory.md) and [transport quality](Checkpoint22A_Transport_Data_Quality_Report.md). Counts describe overlapping source views and are not additive.'''),
      code('''inventory=pd.read_csv(AUDIT/'repository_csv_inventory.csv')
display(inventory.groupby('inspection_status').size().rename('CSV files').to_frame())
display(pd.read_csv(AUDIT/'dataset_coverage_matrix.csv')[['dataset','scale','target','readiness']])'''),
      md('''## 2 · What the external sources actually provide

- [A · NMC811 virtual particles](https://www.nature.com/articles/s43246-024-00728-5): synthetic grain morphology; advertised geometry endpoint returned404. Shape orientation is not crystal orientation.
- [B · NLR NMC532](https://www.nlr.gov/transportation/battery-microstructure-library-data): seven electrode conditions; two small representative TIFFs verified. CBD is reconstructed; recipe fractions are not direct image measurements.
- [C · BIL EBSD dataset14](https://zenodo.org/records/17944360): raw slice14 of galleryscan98/sample52;1.7GB. Galleryscan14 isEDS. Inspected processed2D area2 contains colour images,not numeric orientation arrays.
- [D · LCO1200](https://doi.org/10.1016/j.jpowsour.2026.240694): reported synthetic pore-transport cases; zero actual case files acquired.
- [E · UCL cracking](https://doi.org/10.5522/04/22120061.v1) and [cycling-dependent EBSD](https://doi.org/10.6084/m9.figshare.30879488.v1): original file metadata/licenses verified; large files deferred.

Source API responses,original checksums,license notices and failed requests are retained in `sources/` and `metadata_acquisition_manifest.json`.'''),
      code('''display(pd.read_csv(AUDIT/'NLR_cathode_conditions.csv')[['sample','calendered','coating_thickness_um','pore_fraction_recipe','active_areal_mg_cm2']])
display(pd.read_csv(AUDIT/'representative_image_integrity.csv')[['file','bytes','shape_zyx_json','voxel_um','phase_definition','all_frames_checked']])
display(pd.read_csv(AUDIT/'external_file_inventory.csv')[['source_title','file_name','bytes','file_acquired']])'''),
      code('''import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch
from PIL import Image
NAVY,ORANGE='#13294B','#E84A27'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.labelcolor':NAVY,'text.color':NAVY,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':220})
FIG=AUDIT/'figures';FIG.mkdir(exist_ok=True)
fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
files=['nmc-1-uncal-blackisporepluscbd.tif','nmc-1-uncal-withcbd-w001-binarized.tif']
for ax,name,title in zip(axes,files,['a  Binary CT skeleton · pore + CBD unresolved','b  Three-phase crop · computational CBD']):
    with Image.open(AUDIT/'sources'/name) as im:
        im.seek(im.n_frames//2);arr=np.array(im)
    ax.imshow(arr,origin='lower',interpolation='nearest',extent=[0,arr.shape[1]*.398,0,arr.shape[0]*.398],cmap=ListedColormap(['#FFFFFF',NAVY,ORANGE]),norm=BoundaryNorm([-.5,.5,1.5,2.5],3))
    ax.set(xlabel='In-plane position (µm)',ylabel='In-plane position (µm)',title=title)
    ax.set_aspect('equal')
fig.legend(handles=[Patch(facecolor=NAVY,label='Active material'),Patch(facecolor=ORANGE,label='Reconstructed CBD (panel b)'),Patch(facecolor='white',edgecolor='#999999',label='Pore + CBD (a); pore (b)')],loc='outside lower center',ncol=3,frameon=False)
fig.savefig(FIG/'CP22A_01_NLR_representatives.png');fig.savefig(FIG/'CP22A_01_NLR_representatives.svg')
plt.show()'''),
      md('''**Figure1.** Central sections of two verified `1-UNCAL` files at398nm voxel spacing. The crops have different sizes and are **not registered**; they are shown to audit phase definitions,not to compare co-located microstructure. Panelb's CBD is reconstructed at omega0.01. Embedded72dpi is display metadata and is not voxel calibration. Credit: DOE/NLR/ALLIANCE; the complete original notice accompanies the files. [Source](https://www.nlr.gov/transportation/battery-microstructure-library-data).'''),
      md('''## 3 · Relational organization and legitimate links

The SQLite database separates phases,processing,electrodes,particles,grains,atomic structures,paths,networks,transport quantities and sources. `record_contexts` preserves source IDs,missingness,units,method,T/SOC,quality and provenance. Particle/grain tables remain empty because individual segmentation/indexed grain identities were not verified.

The1,681 DFT/BVSE pairs are valid lower-fidelity input links. Fifty-eight cathode/LiTraj host comparisons have only one host-coordinate candidate and zero full vacancy/path matches. New image sources have no verified atomistic link. BIL sample IDs link catalogue modalities,not automatically the same pixels or atomic structure. No labels are pooled through a crosswalk.'''),
      code('''db=sqlite3.connect(AUDIT/'multiscale_registry.sqlite')
db.execute('PRAGMA foreign_keys=ON')
assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
display(pd.DataFrame(summary['relational_table_counts'].items(),columns=['Table','Records']))
display(pd.read_sql_query('SELECT relationship,count(*) AS records,sum(paired_feature_use_eligible) AS paired_feature_use FROM crosswalk_registry GROUP BY relationship',db))
assert db.execute('SELECT sum(merge_training_labels) FROM crosswalk_registry').fetchone()[0]==0
db.close()'''),
      md('''## 4 · Independence and feature readiness

More paths or patches from existing parents do not create independent materials. Block equivalent structures,paired fidelities,source papers,specimens,volumes and synthetic descendants together. Reserve genuinely new source/specimen groups before future model selection. Never split image patches randomly.

The existing221-entry physical-feature registry is reused with its input-stage/leakage limits. The22-entry microstructure registry identifies what is already reported,what needs indexing/segmentation,and what requires physical simulation. No grain orientation,GB mobility or particle diffusion value is fabricated.'''),
      code('''groups=pd.read_csv(AUDIT/'validation_group_membership_summary.csv')
labels=['Migration paths','Framework groups','Source papers','Conservative components']
values=[61,summary['cathode_frameworks'],summary['cathode_papers'],summary['cathode_strict_components']]
fig,ax=plt.subplots(figsize=(8,3.6),layout='constrained')
ax.barh(labels[::-1],values[::-1],color=[ORANGE,NAVY,NAVY,NAVY])
ax.set(xlim=(0,69),xlabel='Count · different units of independence, not additive',title='Cathode inventory exceeds its independent evidence')
for i,v in enumerate(values[::-1]):ax.text(v+1,i,str(v),va='center',fontweight='bold')
ax.spines[['left','bottom']].set_visible(False);ax.tick_params(axis='y',length=0)
fig.savefig(FIG/'CP22A_02_cathode_independence.png');fig.savefig(FIG/'CP22A_02_cathode_independence.svg')
plt.show()
display(pd.read_csv(AUDIT/'missingness_quality_audit.csv'))
display(pd.read_csv(AUDIT/'microstructure_feature_registry.csv')[['feature','scale','reuse_class','limitation']])'''),
      md('''**Figure2.** Existing61-path cathode cohort under successively different evidence units. Twenty-three framework groups and12 papers are not independent partitions whose counts can be added; their conservative dependency closure has four components. No model fitting or performance inference is involved.

## 5 · Checkpoint22B handoff and change record

**Ready:** verified source-domain atomic data,existing physics tools,NLR coating/loading metadata. **Preprocessing:** calibrated CT geometry and selected EBSD indexing. **Verification:** actual Fuchs/LCO files,source-phase/specimen links. **Simulation:** validated rates,particle diffusion,pore effective transport. **Out of scope for direct supervision:** electrolyte conductivity as cathode conductivity.

Prioritize quantity/input contracts,a small NLR pore-transport feasibility study,and a separately gated atomic mobility pilot. Add particle coupling only after verified orientation/solid transport inputs exist. Retain independent XGBoost and IonPath-ALIGNN/AIGINN components,grouped validation and negative earlier results. Stop here; no22B simulation has been launched.

**All changes in this checkpoint:** seven reports; metadata/representative acquisition and source notices; repository/quality inventories; schema and14 table exports; feature and microstructure availability registries; explicit crosswalks; validation proposal; offline rebuild scripts; automated integrity tests; this executed notebook; two UIUC figures in PNG/SVG. Runtime caches are ignored locally. No previous notebook,data,checkpoint,model or Git history was changed.

Review [the provenance manifest](data_provenance_manifest.csv), [test results](integrity_test_results.json), [execution summary](execution_summary.json), and [all ten assessment answers/22B requirements](Checkpoint22A_Go_NoGo_Decision.md).'''),
      code('''checks=json.loads((AUDIT/'integrity_test_results.json').read_text())
assert checks['successful'] and checks['failures']==checks['errors']==0
display(checks)
assert summary['trained_models']==summary['new_simulations']==0
print('Checkpoint22A complete: investigation and readiness handoff only.')''')
    ]
    nb=n.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python (project .venv)','language':'python','name':'cp22a'},'language_info':{'name':'python','version':platform.python_version()},'checkpoint':'22A investigation only'})
    n.validate(nb);n.write(nb,OUT/'Checkpoint22A_Dataset_Audit.ipynb');print('Created',len(cells),'cells')
if __name__=='__main__':main()
