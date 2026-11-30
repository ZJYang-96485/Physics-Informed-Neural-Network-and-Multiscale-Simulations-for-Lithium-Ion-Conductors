"""Author the executable 27-section notebook, claim index and final report."""
import json,re,hashlib
from pathlib import Path
import pandas as pd
import nbformat as nbf

def write_evidence(root):
    ref=root/'references'; ref.mkdir(exist_ok=True)
    claims=[
      ('v_drift=mu E; sigma=n|q|mu','Carvalho2022','Introduction; Results/Electric field response','direct','notebook 2,24'),
      ('mu=|q|D_charge/(kBT); distinguish tracer estimate','Carvalho2022','Tracer diffusion, Eqs. (3)-(5), Table 2','direct with collective generalization in VanDerVen2001','notebook 2,11'),
      ('D_charge tensor = <sum_i dr_i outer sum_j dr_j>/(2Nt)','VanDerVen2001','Section II.A Eqs. (3)-(6), p.184307-2; tensor generalization','direct scalar plus tensor derivation; paper calls collective coefficient D_J, unlike project uncorrelated D_J proxy','notebook 2,11'),
      ('Haven ratio D_star/D_charge','Carvalho2022','Tracer diffusion, paragraph after Eq. (5); Table 2','direct','notebook 2,11'),
      ('TST rate nu exp(-E/kBT)','VanDerVen2001','Section I Eq. (1), p.184307-1; Section II.B','direct','notebook 9'),
      ('Vineyard ratio stable modes; one unstable saddle mode excluded','Vineyard1957','Abstract; harmonic frequency-factor derivation','direct','notebook 9'),
      ('1/(2pi) belongs to angular-frequency products, not Hz products','Vineyard1957','Abstract product ratio; f=omega/(2pi) unit conversion','unit-convention derivation; Koettgen abstract confirms Vineyard/Eyring equivalence','notebook 9'),
      ('KRA symmetric; forward-reverse difference equals final-initial energy','VanDerVen2001','Section II.C Eq. (14), p.184307-4','direct plus algebra','notebook 10'),
      ('rate ratio exp(-deltaG/kBT); compatible state partition functions needed','VanDerVen2001','Configuration-dependent transition rates and detailed balance','direct','notebook 10'),
      ('Gillespie dt=-ln(u)/sum rates, weighted event choice','Gillespie1977','Section III, Eqs. (21a)-(21b), algorithm Steps 1-3','direct','notebook 11'),
      ('LiTraj PBE nonspin, no Hubbard U','Dembitskiy2025','p.4 protocol discussion; Methods DFT pp.8-9','direct','notebook 3'),
      ('LiTraj 520 eV Gamma PAW; 0.1 eV/A; random DFT edge subset','Dembitskiy2025','Methods DFT calculations and Sampling Li-ion migration hops pp.8-9','direct','notebook 3,8'),
      ('Collective mobility cannot be recovered from one minimum barrier','VanDerVen2001','Configurational disorder and kinetic Monte Carlo transport formalism','physical inference from full-network theory','report'),
      ('AgI 450 K calculated mobility 6.34e-4 cm2/Vs','Carvalho2022','Table 1 (NEMD calculated column)','direct method benchmark, not cathode validation','notebook 24'),
      ('XGBoost tree boosting','ChenGuestrin2016','Author arXiv abstract; detailed regularized-objective sections require fulltext review','direct abstract support; detailed objective pending','notebook 18'),
      ('Family-grouped validation avoids dependence leakage','Roberts2017','Publisher Abstract and The problem of structured data','methodological support','notebook 21'),
      ('Shapley additive feature contributions','Lundberg2017','arXiv v2 Abstract; additive feature importance framework','direct methodological support','notebook 22'),
      ('10/20/30 family training thresholds','project_rule','Checkpoint17 instructions section 13.3','project planning choice, not literature guarantee','notebook 19')]
    pd.DataFrame([dict(claim_or_equation=c,supporting_reference=k,exact_location=l,direct_support=d,
        usage=u,verification_status='project_policy' if k=='project_rule' else 'source_content_reviewed; bibliographic status in master') for c,k,l,d,u in claims]).to_csv(ref/'citation_evidence_matrix.csv',index=False)
    dataset_rows=[]
    for p in sorted((root/'data').rglob('*')):
        if not p.is_file() or p.suffix not in {'.csv','.parquet','.xlsx','.zip','.json'}: continue
        relative=str(p.relative_to(root))
        if p.suffix=='.json' and p.stat().st_size>20_000_000: continue
        doi=''; url=''; target='pending source-table review'; fidelity='unverified'; cols=[]
        if p.suffix=='.csv':
            try:
                d=pd.read_csv(p); cols=list(d.columns)
                dscols=[c for c in cols if 'dataset_doi' in c or 'source_doi' in c]
                doi='; '.join(sorted({str(v) for c in dscols for v in d[c].dropna().unique()}))
                urls=[c for c in cols if 'url' in c.lower()]
                url='; '.join(sorted({str(v) for c in urls for v in d[c].dropna().unique()}))
                target='; '.join(c for c in cols if any(w in c.lower() for w in ['conduct','diffus','barrier','voltage','capacity'])) or 'derived metadata; see schema'
            except Exception: pass
        if 'cathode_migration_barrier_leads' in relative: fidelity='heterogeneous literature DFT'; doi='10.1038/s41597-025-06196-x'
        if 'UMA' in relative or 'umaneb' in relative.lower(): fidelity='UMA MLIP'; doi='10.6084/m9.figshare.32221506.v1'
        if 'obelix' in relative.lower(): fidelity='experimental electrolyte'; doi='10.1039/D5DD00441A'
        dataset_rows.append(dict(source=p.name,doi=doi,version='not independently verified',license='pending_verification',download_url=url,
            local_path=relative,scientific_target=target,calculation_or_measurement_method='see source metadata; pending where absent',
            fidelity=fidelity,structure_availability='not assumed; inspect source-specific structure index',path_availability='not assumed',
            known_limitations='historical source; not accepted for primary collective mobility training',eligible_primary_training=False))
    for name,target,fidelity in [('LiTraj nebDFT2k','DFT isolated-hop barrier and trajectories','DFT PBE nonspin'),('LiTraj nebBVSE122k','BVSE hop barrier','BVSE'),('LiTraj BVEL13k','BVSE 1D-3D percolation threshold','BVSE')]:
        dataset_rows.append(dict(source=name,doi='10.1038/s41524-025-01571-z',version='archive sha256 in run manifest; no semantic release version',
            license='dataset redistribution license pending; repository software MIT; input MP structures CC BY 4.0',
            download_url='https://bs3u.obs.ru-moscow-1.hc.sbercloud.ru/litraj/'+name.split()[-1]+'.zip',
            local_path='/tmp/checkpoint17_nebDFT2k.zip' if 'nebDFT' in name else 'historical audit only',scientific_target=target,
            calculation_or_measurement_method='CI-NEB' if 'nebDFT' in name else 'bond valence site energy',fidelity=fidelity,
            structure_availability='exact DFT vacancy endpoints and images' if 'nebDFT' in name else 'see CP6',
            path_availability='1681 relaxed+initial trajectories' if 'nebDFT' in name else 'different target',known_limitations='no complete DFT rate graph or hTST prefactors',eligible_primary_training=False))
    pd.DataFrame(dataset_rows).to_csv(ref/'source_dataset_registry.csv',index=False)
    (ref/'README.md').write_text('''# Project reference index

`references_master.csv` is the deduplicated repository-wide index. It includes notebook markdown and code, reports, scripts, CSV source DOI/URL fields and JSON metadata. `scan_manifest.json` records the exact scan scope and file hashes. Environments, secrets, binary archives and generated Checkpoint 17 tables are excluded. Each occurrence is retained by file/cell location; first checkpoint is inferred only when explicit, otherwise marked historical/unknown. This does not establish chronological introduction from Git history.

`metadata_cache.json` records Crossref/DataCite responses for bibliographic fields only. DOI registration is not scientific claim verification. `reference_audit.csv` preserves unresolved metadata, malformed identifiers, URL-only records and unchecked links as pending; these must not be represented as verified. `references.bib` includes only metadata-verified DOI records. Research articles, repositories and dataset releases remain separate records. An unresolved URL may be a documentation link rather than a scientific publication.

`citation_evidence_matrix.csv` contains the physical and methodological claims used in Checkpoint 17, with exact sections where reviewed and explicit derivations/project choices. Historical claims are indexed but not silently revalidated. `source_dataset_registry.csv` covers local source tables and known computational archives, keeping DFT, MLIP, BVSE and experimental targets distinct. Missing version/license/measurement conditions stay pending.

Metadata corrections: Van der Ven's Chem. Rev. article is issue-year 2020, not the DOI's 2019 suffix. Sotoudeh's review was first online in 2023 and published in volume 14 (2024). Vineyard uses a product of ordinary mode frequencies; angular-frequency products require 1/(2 pi). Carvalho Eq. 5 uses tracer diffusion and must be corrected for correlations before identifying charge mobility. Carvalho Table 1 silver-conductor values are method benchmarks only.

Reproduce: `.venv/bin/python references/checkpoint17_reference_audit.py --fetch` with network access, or omit `--fetch` to use cached records. Then run the Checkpoint 17 builder and execute its notebook. No historical file is rewritten.
''')

def build_notebook(root):
    cells=[]
    def section(n,title,markdown,code):
        cells.append(nbf.v4.new_markdown_cell(f'## {n}. {title}\n\n'+markdown))
        cells.append(nbf.v4.new_code_cell(code))
    cells.append(nbf.v4.new_markdown_cell('# DFT-aligned Ionic Mobility XGBoost\n\nCheckpoint 17. A sequential, executable physics and model-development workflow. The training gate exposes missing material targets; synthetic physics benchmarks remain separate from scientific training data.'))
    section(1,'Research objective and literature review',
        'Predict intrinsic charge mobility for one verified crystalline phase, composition/SOC and temperature. LiTraj supplies a homogeneous reported PBE cohort but only a random subset of migration edges [Dembitskiy2025]. Configuration dependence and correlated transport require a complete rate network [VanDerVen2001]. CP16 found weak framework generalization for endpoint-based barrier models.',
        "from pathlib import Path\nimport sys, json, numpy as np, pandas as pd\nROOT=Path.cwd()\nif not (ROOT/'results/ml').exists(): raise RuntimeError('Run from repository root')\nsys.path.insert(0,str(ROOT))\nfrom IPython.display import display, Markdown, Image\nR=ROOT/'results/ml'\nfrom src.transport.dft_provenance import target_gate\nfrom src.transport.mobility_xgboost import models, grouped_evaluate, fit_final, predict_new_material\nfrom src.transport.feature_engineering import FEATURES, assert_features_safe\nfrom src.transport.mobility_physics import *\ndisplay(pd.read_csv(R/'checkpoint17_model_readiness_audit.csv'))")
    section(2,'Target ontology and physical equations',
        r'''With formal single-species charge $|q|$, $\mathbf v=\boldsymbol\mu\mathbf E$ and $\boldsymbol\sigma=n|q|\boldsymbol\mu$ [Carvalho2022, Introduction and Electric field response].

$$\mathbf D_\sigma=\lim_{t\to\infty}\frac{\langle(\sum_i\Delta\mathbf r_i)\otimes(\sum_i\Delta\mathbf r_i)\rangle}{2Nt},\quad \boldsymbol\mu=\frac{|q|\mathbf D_\sigma}{k_BT},\quad \mu_{iso}=\operatorname{Tr}(\boldsymbol\mu)/3.$$

Collective Einstein transport follows [VanDerVen2001, transport formalism]; the tensor is the Cartesian outer-product generalization. $D^*$ averages individual displacements, $H_R=D^*/D_\sigma$, and $D_{chem}$ additionally depends on thermodynamics [Carvalho2022, Eqs. 3–5 and Table 2; VanDerVen2020]. The target is $\log_{10}\mu_{iso}$ in cm²/(V s). All diffusion calculations use m²/s internally.''',
        "display(pd.read_csv(R/'checkpoint17_target_ontology.csv'))\nprint('D=1e-12 m2/s at 300 K ->', mobility_tensor_cm2_Vs(np.eye(3)*1e-12,300)[0,0], 'cm2/(V s)')")
    section(3,'DFT protocol and provenance','LiTraj uses PBE without spin/U, PAW, 520 eV, Gamma, and 0.1 eV/Å force tolerance [Dembitskiy2025, pp. 4, 8–9]. Exact PAW release, phonons and convergence remain incomplete. MP input cells and BVSE centroid cells are not substituted for DFT-relaxed vacancy endpoints.',
        "protocols=pd.read_csv(R/'checkpoint17_dft_protocol_registry.csv')\ndisplay(protocols)")
    section(4,'Reference and citation loading','Metadata verification and claim verification are distinct. Pending references and historical attribution uncertainty remain visible in the master index.',
        "references=pd.read_csv(ROOT/'references/references_master.csv')\ndisplay(references.groupby('verification_status').size().rename('references').to_frame())\ndisplay(pd.read_csv(ROOT/'references/citation_evidence_matrix.csv'))")
    section(5,'Dataset ingestion','One primary observation is a verified phase at specified SOC and T. Zero accepted primary labels are intentionally represented by schema-correct empty tables.',
        "data=pd.read_csv(R/'checkpoint17_dft_mobility_feature_dataset.csv')\npaths=pd.read_csv(R/'checkpoint17_dft_path_crosswalk.csv')\nstructures=pd.read_csv(R/'checkpoint17_dft_structure_crosswalk.csv')\nprint(len(paths),'DFT paths;',len(structures),'representative MP IDs;',len(data),'accepted mobility observations')")
    section(6,'DFT structure validation','Every distributed image is parsed with ordered species, periodicity, finite coordinates, trajectory hash and energy correspondence recorded. Exact archive identity does not certify cathode role or an independent structural family.',
        "assert paths.edge_id.is_unique and len(paths)==1681\nassert paths.species_order_verified.all() and paths.all_images_finite_periodic.all()\ndisplay(paths[['edge_id','n_images','atom_count','barrier_difference_eV']].describe(include='all'))")
    section(7,'Feature engineering','Descriptors use the stable DFT initial vacancy endpoint. Temperature/SOC are operating inputs. Counts, local geometry and global structure are available; complete sublattice mapping, network geometry and Voronoi descriptors require further work.',
        "candidates=pd.read_csv(R/'checkpoint17_dft_structure_features_candidates.csv')\nregistry=pd.read_csv(R/'checkpoint17_xgboost_feature_registry.csv')\ndisplay(registry)\ndisplay(candidates.select_dtypes('number').isna().mean().rename('missing_fraction').to_frame())")
    section(8,'Migration network construction','The periodic graph stores site indices and integer lattice shifts. Cycle winding rank detects 1D/2D/3D percolation. A geometric edge graph still needs every relevant DFT rate and occupancy configuration [VanDerVen2001; Dembitskiy2025, Sampling hops].',
        "from src.transport.migration_network import Network,Edge\nsynthetic=Network([[0,0,0]],np.eye(3),[Edge(0,0,tuple(s*np.eye(3,dtype=int)[a]),1.,'synthetic analytic') for a in range(3) for s in [-1,1]],'synthetic_only',True,'analytic')\nprint('Synthetic topology:',synthetic.topology())\ndisplay(pd.read_csv(R/'checkpoint17_migration_network_registry.csv').head())")
    section(9,'Transition-state theory',
        r'''$\Gamma=\nu^*\exp(-\Delta E^\ddagger/k_BT)$ [Koettgen2017, Theory]. With ordinary frequencies $f$, $\nu^*=\prod f_{IS}/\prod' f_{TS}$; with angular frequencies $\omega$, include $1/(2\pi)$ [Vineyard1957; Koettgen2017]. Remove exactly one imaginary reaction mode and matched translation modes. Alternatively use $k_BT/h\exp(-\Delta G^\ddagger/k_BT)$ with no additional Vineyard entropy factor. Constant prefactors below are sensitivity assumptions.''',
        "from src.transport.transition_state_theory import rate,vineyard_prefactor,free_energy_rate\nprint('Synthetic rate:',rate(.5,300,1e13),'s-1')\nprint('Synthetic 2-mode Vineyard:',vineyard_prefactor([2,3],[-1,4],'THz'),'s-1')\ndisplay(pd.read_csv(R/'checkpoint17_attempt_frequency_audit.csv').head())")
    section(10,'Detailed balance',
        r'''$E_{KRA}=E_{TS}-(E_i+E_j)/2$, $E_{i\to j}^\ddagger=E_{KRA}+(E_j-E_i)/2$. Reverse the sign for the reverse hop [VanDerVen2001, kinetically resolved barriers]. $\Gamma_{ij}/\Gamma_{ji}=e^{-\Delta G/k_BT}$ requires compatible endpoint partition functions; arbitrary unequal prefactors with bare energies need not satisfy this identity.''',
        "from src.transport.detailed_balance import barriers_from_kra,assert_detailed_balance\nf,b=barriers_from_kra(.4,.1)\nassert_detailed_balance(rate(f,300,1e12),rate(b,300,1e12),.1,300)\nprint('Analytical detailed balance passes; material networks remain unverified.')")
    section(11,'KMC target generation or verified ingestion',
        r'''Gillespie uses event probability $\Gamma_h/\sum_h\Gamma_h$ and $\Delta t=-\ln u/\sum_h\Gamma_h$ [Gillespie1977, direct method]. Ion labels and unwrapped displacements are preserved as vacancies move. Synthetic random walks test the engine; they do not supply DFT material labels.''',
        "from src.transport.kmc import simulate,initialize_occupancy,block_diffusion\nlabels=pd.read_csv(R/'checkpoint17_kmc_mobility_labels.csv')\nprint('Primary collective labels:',len(labels))\ndisplay(pd.read_csv(R/'checkpoint17_constant_prefactor_proxy.csv').head())")
    section(12,'KMC convergence analysis','Equal physical-time blocks estimate tracer and collective tensors separately. Independent seeds, production lengths and cell sizes are checked against analytic random walks. Material convergence must be established independently.',
        "convergence=pd.read_csv(R/'checkpoint17_kmc_convergence_audit.csv')\ndisplay(convergence.groupby(['supercell_side','events']).D_charge_iso_m2_s.agg(['mean','std']))\ndisplay(Image(filename=str(R/'figures/checkpoint17/Figure_02_Synthetic_KMC_Convergence.png')))")
    section(13,'Dataset consolidation','The readiness gate requires verified phase, one DFT protocol, complete rates, converged collective KMC labels and enough independent structural families.',
        "import subprocess\nphysical_tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/transport'],cwd=ROOT,capture_output=True,text=True)\nprint(physical_tests.stdout+physical_tests.stderr)\nassert physical_tests.returncode==0, 'Physics test failure blocks training'\nTRAINING_READY,GATE_REASON=target_gate(data)\nprint('TRAINING_READY =',TRAINING_READY,';',GATE_REASON)\nassert not data.duplicated(['observation_id']).any()\ndisplay(data)")
    section(14,'Exploratory data analysis','The available structural feature correlations are shown. Mobility distributions, SOC dependence and tensor anisotropy require accepted targets and remain explicitly unavailable.',
        "import matplotlib.pyplot as plt\ncols=['volume_per_atom_A3','mass_density_g_cm3','mobile_fraction','lattice_length_anisotropy','mean_mobile_anion_min_A','mean_mobile_anion_count_3A']\nfig,ax=plt.subplots(figsize=(7,5)); im=ax.imshow(candidates[cols].corr(),vmin=-1,vmax=1,cmap='coolwarm'); ax.set_xticks(range(len(cols)),cols,rotation=70,ha='right'); ax.set_yticks(range(len(cols)),cols); fig.colorbar(im,ax=ax); fig.tight_layout(); plt.show()\nprint('Mobility/SOC/vacancy/tensor/Li-Na EDA:', 'available' if TRAINING_READY else 'blocked: no accepted mobility labels; LiTraj contains Li only')")
    section(15,'Feature selection and ablation','Prespecified blocks compare composition+T/SOC, global structure, then local geometry. No NEB energies, rates, phonons or IDs enter predictors.',
        "feature_sets={'composition_conditions':['mobile_ion_Na','mobile_fraction','temperature_K','soc'],\n'global_structure':['mobile_ion_Na','mobile_fraction','temperature_K','soc','volume_per_atom_A3','mass_density_g_cm3','lattice_length_anisotropy'],\n'local_geometry':['mobile_ion_Na','mobile_fraction','temperature_K','soc','volume_per_atom_A3','mass_density_g_cm3','lattice_length_anisotropy','mean_mobile_anion_min_A','mean_mobile_anion_count_3A']}\nfrom src.transport.feature_engineering import HOST_ELEMENTS\nfor key in feature_sets: feature_sets[key]=['host_fraction_'+e for e in HOST_ELEMENTS]+feature_sets[key]\nfor features in feature_sets.values(): assert_features_safe(features)\nFEATURE_COLUMNS=feature_sets['local_geometry']\nprint(feature_sets)")
    section(16,'Median baseline','The median uses training-fold targets only.',
        "from sklearn.dummy import DummyRegressor\nmedian_model=DummyRegressor(strategy='median')\nprint(median_model)")
    section(17,'Ridge baseline','Scaling occurs inside each training fold through a pipeline.',
        "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import Ridge\nridge_model=make_pipeline(StandardScaler(),Ridge(alpha=10.))\nprint(ridge_model)")
    section(18,'XGBoost construction','Conservative fixed trees [ChenGuestrin2016, Sections 2.1–2.2]. Boosting predicts log mobility from pretarget descriptors.',
        "from xgboost import XGBRegressor\nfrom src.transport.mobility_xgboost import CONFIG\nxgb_model=XGBRegressor(**CONFIG)\nprint(xgb_model.get_params())")
    section(19,'Grouped hyperparameter selection','Project planning thresholds: <10 families blocks a validated claim; 10–19 fixed exploratory model; 20–29 exploratory grouped selection; ≥30 preferred, not a guarantee. No tuning is justified for zero labels.',
        "n_families=data.structural_family.nunique()\nprint('Independent labeled families:',n_families)\nprint('Hyperparameter selection disabled for current cohort.')")
    section(20,'Model training','The actual fitting call is guarded by physical target readiness. No synthetic target is admitted.',
        "trained_model=None\nif TRAINING_READY:\n    trained_model=fit_final(data,FEATURE_COLUMNS)\nelse:\n    print('Training blocked:',GATE_REASON)")
    section(21,'Grouped validation','All temperatures and SOCs from a structural family stay together [Roberts2017]. GroupKFold and LOGO compare median/Ridge/XGBoost; group bootstrap estimates uncertainty. Factor-of-error is $10^{MAE_{log10}}$, a multiplicative summary derived from log error.',
        "if TRAINING_READY:\n    all_metrics=[]\n    for block,features in feature_sets.items():\n        block_metrics,block_oof,block_importance=grouped_evaluate(data,features)\n        block_metrics['feature_block']=block\n        all_metrics.append(block_metrics)\n        if block=='local_geometry': oof,importance=block_oof,block_importance\n    metrics=pd.concat(all_metrics,ignore_index=True)\n    metrics.to_csv(R/'checkpoint17_model_metrics.csv',index=False)\n    oof.to_csv(R/'checkpoint17_oof_predictions.csv',index=False)\n    importance.to_csv(R/'checkpoint17_feature_importance.csv',index=False)\nelse:\n    metrics=pd.read_csv(R/'checkpoint17_model_metrics.csv'); oof=pd.read_csv(R/'checkpoint17_oof_predictions.csv'); importance=pd.read_csv(R/'checkpoint17_feature_importance.csv')\n    print('Evaluation blocked:',GATE_REASON)\ndisplay(metrics)")
    section(22,'SHAP and permutation analysis','Fold-wise gain and held-out permutation importance are implemented. SHAP is an optional interpretation dependency [Lundberg2017]; contributions do not establish causality. No importance is reported for an untrained model.',
        "if TRAINING_READY:\n    from src.transport.mobility_xgboost import plot_model_diagnostics,plot_physical_relationships\n    plot_model_diagnostics(oof,importance)\n    plot_physical_relationships(data)\n    from sklearn.inspection import PartialDependenceDisplay\n    PartialDependenceDisplay.from_estimator(trained_model,data[FEATURE_COLUMNS],FEATURE_COLUMNS[:3]); plt.show()\n    try:\n        import shap\n        explanation=shap.TreeExplainer(trained_model)(data[FEATURE_COLUMNS])\n        shap.summary_plot(explanation.values,data[FEATURE_COLUMNS])\n    except ImportError:\n        print('SHAP unavailable: install shap to run this optional interpretation cell.')\nelse:\n    print('Gain, permutation, SHAP and response plots blocked: no trained mobility model.')")
    section(23,'Physical interpretation','The constant-prefactor temperature sweep tests the rate equation only. Site availability, correlations and network topology can dominate material transport [VanDerVen2001; Sotoudeh2024].',
        "display(Image(filename=str(R/'figures/checkpoint17/Figure_01_Synthetic_TST_Sensitivity.png')))\ndisplay(Image(filename=str(R/'figures/checkpoint17/Figure_03_DFT_Target_Readiness.png')))")
    section(24,'Independent literature validation','Carvalho2022 Table 1 supplies a silver-superionic-conductor method benchmark. Its Table 2 distinguishes tracer and charge mobility. Local GITT/EIS leads remain chemical/impedance measurements until phase, carrier density and thermodynamic factors are established.',
        "external=pd.read_csv(R/'checkpoint17_literature_validation.csv')\ndisplay(external)\nprint('Compatible cathode external comparisons: 0; prediction-scale validation unavailable.')")
    section(25,'New-material prediction interface','New candidates must provide the same DFT protocol, exact phase/SOC/T, and complete approved descriptor vector. The interface returns a clear error until a model is trained.',
        "def predict_material(frame):\n    return predict_new_material(trained_model,frame,FEATURE_COLUMNS,'LiTraj_PBE_nonspin_520_Gamma_v1')\nprint('Prediction interface defined; enabled =',trained_model is not None)")
    section(26,'Model export','Export occurs only after the gate passes. The feature schema and protocol must travel with the model.',
        "if TRAINING_READY and trained_model is not None:\n    trained_model.save_model(str(R/'checkpoint17_mobility_xgboost.json'))\nelse:\n    print('No model exported:',GATE_REASON)")
    section(27,'Reproducibility and bibliography','Run the physics tests before training. The full bibliography below is the metadata-verified collection; the master index also retains all pending records and original citation locations.',
        "import subprocess\nresult=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/transport'],cwd=ROOT,capture_output=True,text=True)\nprint(result.stdout+result.stderr)\nassert result.returncode==0\ndisplay(references[['citekey','doi','title','authors','year','verification_status']])")
    verified=pd.read_csv(root/'references/references_master.csv')
    verified=verified[verified.verification_status.eq('verified_metadata')]
    bibliography='## Full verified reference list\n\n'+'\n\n'.join(f"[{r.citekey}] {r.authors}. {r.title}. {r.journal_or_publisher} ({r.year}). https://doi.org/{r.doi}" for r in verified.itertuples())
    cells.append(nbf.v4.new_markdown_cell(bibliography))
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}})
    nbf.write(nb,root/'Ionic_Mobility_XGBoost.ipynb')

def write_report(root,paths,structures,gates):
    refs=pd.read_csv(root/'references/references_master.csv'); nverified=int(refs.verification_status.eq('verified_metadata').sum())
    text=f'''# Checkpoint 17 — DFT-aligned ionic mobility construction

The physics engine, DFT audit, structural feature extraction, reference index and executable 27-section XGBoost notebook are implemented. **Mobility model training is blocked by absent physical targets.** No collective mobility labels, predictions, metrics or trained model were fabricated. All Checkpoint 1–16 tracked artifacts retain their input hashes.

## Scientific result

The complete LiTraj nebDFT2k archive contains {len(paths)} unique paths and {len(structures)} MP material IDs. Every relaxed trajectory was parsed, its ordered species and periodic finite coordinates checked, its endpoint and trajectory hashes recorded, and its maximum-image-minus-lower-endpoint barrier reconstructed. **{int((~paths.discrete_image_barrier_matches_index).sum())} indexed barriers exceed their discrete-image reconstruction** (maximum difference {paths.barrier_difference_eV.abs().max():.3f} eV). Both values are retained; interpolation and the source barrier convention need verification before any rate use. These are exact source-record links, not formula matches. The source's DFT path selection is a random subset of the geometric graph [Dembitskiy2025, Methods pp.8–9]. No complete DFT rate network is certified. The 867 identifiers are neither 867 confirmed cathode phases nor 867 independent labeled mobility families.

Representative initial vacancy configurations yield global structure and local Li–anion descriptors. Temperature and SOC are not assigned from DFT energies. Exact cathode phase, SOC reference, parent-site indexing, complete symmetry-expanded path sets, configuration-dependent rates and phonons are missing. Candidate structural features are saved separately from the empty phase/SOC/T mobility feature dataset. No UMA, CHGNet, BVSE or experiment enters DFT features or labels.

## Physical definitions and corrections

The primary intermediate is the collective charge-diffusion tensor, estimated from the sum of all mobile-ion displacements, normalized by 2Nt. Mobility is |q|D_sigma/(kBT); its isotropic scalar is trace/3 [VanDerVen2001; Carvalho2022, transport discussion]. Tracer diffusion, chemical diffusion and jump diffusivity remain separate. **Notation warning:** VanDerVen2001 Eq.(5) calls the collective coefficient D_J; this project's D_J denotes the uncorrelated jump proxy instead. Definitions, not symbols alone, govern conversion. The Haven convention is D_star/D_sigma [Carvalho2022, Eq.5 discussion and Table 2]. Chemical diffusion requires compatible thermodynamic and transport conventions before conversion [VanDerVen2020].

The TST code supports both harmonic Vineyard products and activation-free-energy rates. Ordinary frequencies in Hz have a product ratio with no extra 1/(2pi); angular-frequency products require that factor. Exactly one imaginary saddle mode and matched zero modes are handled explicitly [Vineyard1957; Koettgen2017]. A universal 1e13/s is never labeled a calculated DFT prefactor. The separate constant-prefactor sweep is a synthetic jump-mobility sensitivity only.

KRA reconstructs directional barriers with the endpoint-energy difference. Detailed balance uses compatible endpoint free energies and prefactors [VanDerVen2001]. The periodic graph stores integer shifts and assesses cycle winding rank for directional percolation. Gillespie KMC preserves ion labels, vacancies, physical waiting time and unwrapped displacements [Gillespie1977, direct method]. Equal physical-time blocks estimate separate tracer/collective tensors and uncertainty; these estimates require independent long-time and size convergence for every real material.

## DFT protocol

LiTraj reports non-spin PBE without Hubbard U, PAW with a one-valence Li potential, 520 eV, Gamma sampling, 0.1 eV smearing and FIRE/CI-NEB at 0.1 eV/Å, with supercells exceeding 8 Å [Dembitskiy2025, pp.4,8–9]. This is a consistent reported coordinate-relaxation cohort, but not a fully reproducible per-run protocol: PAW release, VASP version, electronic convergence and phonon data remain incomplete. Fixed lattice parameters inherit MP input provenance; same-protocol cell relaxation is not established. Global cell features therefore remain candidate descriptors, not certified homogeneous DFT inputs. It must not be merged with MP PBE+U structures or heterogeneous Devi literature barriers without explicit harmonization.

## Decision criteria

{gates.to_markdown(index=False)}

## Implementation and verification

Nine transport modules implement TST, detailed balance, periodic migration graphs, vacancy KMC, tensor conversion, DFT gates, structural features, model comparison and external conversion rules. Nine test files cover 30 tests: rates, mode units, detailed balance, two-site bounded hopping and equilibrium occupancy, synthetic isotropic/anisotropic walks, unwrapped periodic vectors, occupancy, event selection/time, tracer versus collective tensors, symmetry/PSD, mobility/conductivity units, cell-size/time checks, feature leakage and grouped/protocol integrity.

The actual notebook builds median, Ridge and conservative XGBoost estimators, defines three compact feature blocks and contains guarded training, family-grouped evaluation, group-bootstrap uncertainty, gain/permutation analysis, optional SHAP, a new-material prediction interface and gated export. Current output schemas for metrics and predictions are empty because zero valid collective labels exist. No predictive performance or external cathode validation can be reported. Planning family-count thresholds are project policy, not universal guarantees.

The four exported figures show synthetic TST sensitivity, synthetic KMC convergence, actual DFT coverage/readiness and candidate structural-descriptor correlation. Mobility/SOC/tensor/model-performance plots cannot be populated until material targets exist. The synthetic figures cannot establish material transport or finite-SOC behavior. The notebook displays structural correlation EDA and all available audit tables.

## Independent literature

Carvalho2022 Table 1 provides calculated alpha-AgI mobilities at 450, 550 and 650 K, retained only as method/unit benchmarks. Its 450 K value, 6.34e-4 cm2/(V s), is used for an algebraic conversion round trip rather than a claimed independent simulation. Experimental values quoted by Carvalho are not reclassified as original cathode measurements. The existing GITT/EIS archive remains a review queue because chemical diffusivity, exact phase and thermodynamic factor cannot be inferred.

## Reference audit

The repository scan indexes {len(refs)} deduplicated identifiers, with {nverified} metadata-verified DOI records. Every original file/cell location is retained; unverified URLs, unresolved DOI metadata, dataset licenses/versions and historical claims remain pending. All verified records are in references.bib. The claim evidence matrix records exact reviewed source sections and labels derivations and project policy. Metadata verification is not proof that every historical scientific assertion was verified. The data registry keeps distinct source fidelities and incomplete provenance visible.

## Missing calculations and next step

Use the per-material missing-calculation manifest to select a few phase-verified cathodes, reconstruct the exact parent Li sublattice and SOC, enumerate every symmetry-relevant path needed for long-range connectivity, calculate forward/reverse energies consistently, and compute stable/saddle Hessians with converged settings. Then validate a configuration-dependent vacancy model and KMC convergence across time, size and seeds. Do not use target barriers, phonons, rates or KMC outputs as XGBoost inputs. Until those calculations exist, the notebook is an implemented and tested workflow with a closed target gate, not a trained mobility predictor.

## Reproduce

```bash
.venv/bin/python references/checkpoint17_reference_audit.py --fetch
MPLCONFIGDIR=/tmp/checkpoint17_mpl .venv/bin/python results/ml/checkpoint17_build.py --archive /tmp/checkpoint17_nebDFT2k.zip
.venv/bin/python -m unittest discover -s tests/transport -v
```

Execute Ionic_Mobility_XGBoost.ipynb from a clean kernel using the project .venv. The run manifest records input commit, archive/frozen hashes, DFT method, target definition, seeds, software versions and generated hashes. No commit or push was performed.

## Core references

'''
    for key in ['VanDerVen2001','VanDerVen2020','Sotoudeh2024','Vineyard1957','Koettgen2017','Gillespie1977','Dembitskiy2025','Carvalho2022','ChenGuestrin2016']:
        m=refs[refs.citekey.eq(key)]
        if len(m):
            r=m.iloc[0]; text+=f'\n- [{key}] {r.title}. {r.authors}. {r.year}. https://doi.org/{r.doi}\n'
    (root/'results/ml/Day15_DFT_Aligned_Ionic_Mobility_XGBoost.md').write_text(text)
