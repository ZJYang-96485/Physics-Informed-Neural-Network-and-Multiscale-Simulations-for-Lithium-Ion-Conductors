"""Build the concise main notebook from saved results; never retrain or query MP."""
import argparse,os,sys,time,json
from pathlib import Path
sys.dont_write_bytecode=True
import nbformat as nb
ROOT=Path(__file__).resolve().parents[1]
STUDY='results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement'
def notebook():
    md=nb.v4.new_markdown_cell;code=nb.v4.new_code_cell
    return nb.v4.new_notebook(cells=[
    md("""# Physics-informed ML for battery cathode transport
<span style="color:#13294B">**UIUC senior design · Current study: Checkpoint 22N**</span>

We aim to help researchers compare cathode materials by learning how atomic surroundings and proposed ion hops relate to energy variation along a path. The present model predicts **Li DFT sampled-profile energy ranges**, an intermediate task toward practical transport modeling.

This concise notebook reviews saved results. It does not train models, download data or launch physical simulations. [Detailed executed study](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/Checkpoint22N_Review.ipynb) · [Executive report](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/Executive_Report.md) · [Presentation figures](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/Checkpoint22N_Presentation_Figures.pdf)"""),
    code("""from pathlib import Path
import json, os
import pandas as pd
from dotenv import load_dotenv
from IPython.display import display, Image, Markdown

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents]
            if (p / 'results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/protocol.json').exists())
STUDY = ROOT / 'results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement'
def table(name): return pd.read_csv(STUDY / name)
def saved_json(name): return json.loads((STUDY / name).read_text())
figures = table('figure_manifest.csv').set_index('number')
def show_figure(number):
    row = figures.loc[number]
    display(Image(filename=str(STUDY / 'figures' / (row.stem + '.png')), width=1050))
    display(Markdown(row.caption))
load_dotenv(ROOT / '.env', override=False)
print('Saved Checkpoint 22N results located.')"""),
    md("""## 1. Materials Project setup and dataset
Materials Project remains available for composition, crystal structures, electrode properties and stability context. The API key stays in the ignored .env file; the optional client below is only created when explicitly called. No API call is needed to review cached results.

The current transport training data come from the qualified LiTraj profile population, not from MP voltage labels. Older experimental and NEB tables remain separate until their target, phase and path correspondence is verified."""),
    code("""def materials_project_client():
    key = os.getenv('MP_API_KEY')
    if not key:
        raise RuntimeError('Set MP_API_KEY in .env before explicitly using Materials Project.')
    from mp_api.client import MPRester
    return MPRester(key)

print('Materials Project key configured:', bool(os.getenv('MP_API_KEY')))
data = table('data/Dataset_P_Qualified_Profile_Ranges_v1.csv')
groups = table('group_registry.csv')
display(pd.DataFrame({
    'Population': ['DFT sampled profiles', 'Coordinate groups', 'Host-composition groups',
                   'Li records', 'Na records', 'Source publications'],
    'Count': [len(data), groups.framework_group.nunique(), groups.host_component.nunique(),
              int((data.mobile_ion == 'Li').sum()), int((data.mobile_ion == 'Na').sum()),
              data.publication_id.nunique()]
}))
assert len(data) == 1681
show_figure(1)"""),
    md(r"""## 2. Inputs and physical target
The target is $y_{\rm range}=\max_i E_i-\min_i E_i$ in eV. A sampled maximum need not be a transition state, and this range is not automatically a forward/reverse NEB barrier, diffusion coefficient or conductivity.

Composition and chemistry, stable-site geometry and proposed-path geometry form the 27-feature physics block. The 28th optional feature is an **independently generated, exact-paired BVSE range**. Midpoint descriptors use a deterministic geometric midpoint, never a target saddle. An unseen query needs exact structure/path inputs; a formula alone is insufficient."""),
    code("""blocks = saved_json('refinement_feature_blocks.json')
display(pd.DataFrame([
    {'Input block': name, 'Variables': ', '.join(blocks[name])}
    for name in ['chemistry', 'structure', 'pathway']
]))
display(Markdown('**Optional independent BVSE input:** BVSE_input_eV. '
                 'Mobile-ion identity is constant Li in this training population, so Na transfer is unvalidated.'))
feature_registry = table('feature_availability_and_leakage.csv')
assert feature_registry.valid_percent.eq(100).all()
display(feature_registry[['feature', 'units', 'unique_values']])"""),
    md(r"""## 3. Models and underlying mathematics
- **XGBoost:** $\hat y=\sum_m f_m(x)$. Each decision tree splits input variables into regions and assigns a learned leaf value; regularization limits complexity.
- **Gaussian process:** $\mu_*=k_*^T K^{-1}y$, $\sigma_*^2=k_{**}-k_*^T K^{-1}k_*$. Saved training normalization and observation-noise conventions complete the prediction.
- **AIGINN:** a trained neural readout over a frozen bulk ALIGNN/MPT encoder. Symmetric endpoint features $z=[(g_i+g_f)/2,|g_f-g_i|,(h_i+h_f)/2,|h_f-h_i|]$ pass through training-only scaling/PCA and a softplus head with physical descriptors.

Endpoint symmetry and nonnegative neural output are physical constraints. They do not establish a transport PDE model or a new PINN. All preprocessing and model selection stay inside grouped training folds; three neural seeds are retained. Training groups have comparable loss weight $w_i=N/(G n_{g(i)})$ for weighted regressions/readouts; the GP uses an ordinary Gaussian likelihood."""),
    md("""## 4. What the models currently achieve
Three outer folds hold out connected host-composition groups; two inner folds choose configurations. All models below share the same 1,681 held-out records and 594 host units. Group MAE averages errors within each group, then across groups.

The original 22M neural result of 0.244 eV reproduces. The revised ensemble has the lowest point estimate, but its gain over that result is statistically unresolved. The revised AIGINN–GP difference is also unresolved. BVSE assistance and more training groups offer clearer benefits within this source."""),
    code("""metrics = table('model_metrics.csv')
chosen = ['Median', 'XGBoost', 'RandomForest', 'GP', 'AIGINN', 'Average']
summary = metrics.query("scheme == 'host_chemistry' and block == 'BVSE'").set_index('model').loc[chosen]
display(summary[['records', 'groups', 'group_MAE_eV', 'bootstrap_low_eV', 'bootstrap_high_eV']].round(4))
show_figure(3)
show_figure(5)"""),
    md("""## 5. Material selection and next evidence
Only LMSO and LFPOF among the 15 shortlisted systems have exact-path inputs for the new model. Existing LMSO proposals are unrelaxed geometries from known parents, not independently discovered synthesis-ready materials.

The 1,681 profiles are broad Li solids rather than 1,681 verified cathodes. One source, zero Na labels, absent family annotations and broad uncertainty limit extrapolation. The literature releases overlap existing records and do not yet provide independent compatible profile-range validation.

Retain GP as a practical uncertainty-bearing reference and the frozen-MPT neural model as a comparator. Prioritize independent phase/path-matched Li/Na cathode data, directional/convergence provenance, synthesis and stability evidence. Rates, particle/electrode transport and physical simulations require separate qualified inputs and approvals."""),
    code("""coverage = table('fifteen_material_coverage.csv')
display(coverage[['candidate_id', 'mobile_ion', 'training_records', 'framework_groups', 'predicted_paths', 'status']])
display(saved_json('external_feasibility.json'))
checks = saved_json('verification_tests.json')
print('Checkpoint 22N scientific verification:', checks['tests'], 'tests; passed =', checks['passed'])
assert checks['passed']
print('Review complete; no training, network requests or physical calculations executed.')"""),
    md("""## Documentation and cleanup
[Technical progress report](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/Senior_Design_Technical_Progress_Report.md) · [References](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/References.md) · [Historical context](docs/HISTORY.md) · [Cleanup record](docs/REPOSITORY_CLEANUP.md)

This overview replaces the earlier long electrolyte prototype. The cleanup retired six other root notebooks and fifteen outdated figures, removed disposable caches, and moved the MP helper to src/data/materials_project_features.py. Source datasets, trained model states and checkpoint evidence remain unchanged; retired tracked files are recoverable from the recorded pre-cleanup Git commit."""),
    ],metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python'),language_info=dict(name='python'),project_view='concise saved-results overview',training=False,network_requests=False))
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--execute',action='store_true');args=parser.parse_args();book=notebook()
    if args.execute:
        from jupyter_client import KernelManager
        from nbclient import NotebookClient
        runtime=Path('/tmp/battery_project_overview_runtime');runtime.mkdir(exist_ok=True)
        km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip=str(runtime/'k'),connection_file=str(runtime/'kernel.json'))
        km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
        started=time.monotonic()
        try:NotebookClient(book,km=km,timeout=180,resources={'metadata':{'path':str(ROOT)}}).execute(env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        finally:
            if km.has_kernel:km.shutdown_kernel(now=True)
        result=dict(code_cells=sum(c.cell_type=='code' for c in book.cells),errors=0,actual_seconds=time.monotonic()-started,model_fits=0,network_requests=0,physical_simulations=0)
        (ROOT/'docs/overview_execution.json').write_text(json.dumps(result,indent=2)+'\n')
    nb.write(book,ROOT/'battery_materials_project.ipynb')
    print('Main overview written:',len(book.cells),'cells; executed =',args.execute)
if __name__=='__main__':main()
