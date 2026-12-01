"""Document CP18 in its notebook without changing scientific results or timing.

Markdown is embedded when authoring, so the review kernel gains no dependency.
The original completed sprint is retained separately from this documentation
follow-up. No estimator, calculator, network client or git mutation is used.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import nbformat

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / 'results/ml'
NOTEBOOK = ROOT / 'Checkpoint18_Complete_Network_Preparation.ipynb'
RECORD = R / 'checkpoint18_notebook_documentation_revision.json'
SNAPSHOT = R / 'checkpoint18_sources/notebook_before_documentation_revision'
sys.path.insert(0, str(R))
from checkpoint18_preflight import verify, sha


def artifacts():
    paths = {NOTEBOOK, R / 'Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md'}
    for folder, pattern in [(R, 'checkpoint18*'), (ROOT / 'src/transport', 'checkpoint18*'),
                            (ROOT / 'tests/transport', 'test_checkpoint18*')]:
        for p in folder.glob(pattern):
            if p.is_file():
                paths.add(p)
            elif p.is_dir():
                paths.update(q for q in p.rglob('*') if q.is_file() and '__pycache__' not in q.parts)
    for folder in [ROOT / 'references/checkpoint18', R / 'figures/checkpoint18']:
        paths.update(p for p in folder.rglob('*') if p.is_file())
    return sorted(paths)


def code_hashes(nb):
    return [hashlib.sha256(c.source.encode()).hexdigest() for c in nb.cells if c.cell_type == 'code']


def snapshot():
    verify()
    if RECORD.exists():
        record = json.loads(RECORD.read_text())
        for name, meta in record['preserved_files'].items():
            if sha(ROOT / meta['snapshot']) != meta['sha256']:
                raise ValueError('Preserved documentation input changed: ' + name)
        print('Original completed sprint and notebook already preserved.')
        return
    names = ['Checkpoint18_Complete_Network_Preparation.ipynb'] + [
        'results/ml/' + name for name in [
            'checkpoint18_build_notebook.py', 'checkpoint18_notebook_execution.json',
            'checkpoint18_isolated_review_execution.json', 'checkpoint18_run_manifest.json',
            'checkpoint18_final_verification.json', 'checkpoint18_format_integrity.json',
            'checkpoint18_verify_artifacts.py', 'checkpoint18_workflow_catalog.py',
            'checkpoint18_workflow_manifest.json', 'checkpoint18_artifact_index.md',
            'checkpoint18_progress.md', 'Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md']]
    saved = {}
    for name in names:
        p = ROOT / name
        target = SNAPSHOT / (name + '.snapshot')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(p.read_bytes())
        saved[name] = {'snapshot': str(target.relative_to(ROOT)), 'sha256': sha(p)}
    m = json.loads((R / 'checkpoint18_run_manifest.json').read_text())
    record = dict(revision='CP18_notebook_documentation_v1', status='in_progress',
        requested_scope='Document all CP18 changes in the preparation notebook',
        started_UTC=datetime.now(timezone.utc).isoformat(),
        original_sprint_generated_UTC=m['generated_UTC'],
        original_sprint_elapsed_wall_hours=m['elapsed_wall_hours'],
        baseline_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        original_code_cell_sha256=code_hashes(nbformat.read(NOTEBOOK, as_version=4)),
        preserved_files=saved, scientific_data_changed=False, ML_fitted=False, DFT_launched=False)
    RECORD.write_text(json.dumps(record, indent=2) + '\n')
    print('Preserved original notebook, completion evidence and sprint timing.')


def change_log():
    summary = r'''## Change log — Checkpoint 18

This records the completed preparation work relative to the preserved
Checkpoints 1–17. The numbered analysis below remains the short review route;
implementation details and the complete file inventory are expandable.

<details>
<summary><strong>Changes by area, evidence and remaining limits</strong></summary>

| Area | Implemented change and result | Evidence / remaining limit |
| --- | --- | --- |
| Preservation | Froze 692 historical inputs and kept all earlier notebooks, source labels and code. | [Input hashes](results/ml/checkpoint18_input_manifest.json); no commit or push. |
| Source labels | Reconstructed all 1,681 LiTraj paths; explained 262 differences by internal energy minima and the source all-image range. | [Barrier reconciliation](results/ml/checkpoint18_litraj_barrier_reconciliation.csv); source values unchanged; discrete maxima are not verified saddles. |
| Counts and independence | Verified 867 distributed parent IDs versus 876 publication structures; audited 651 compositions, 826 structure-equivalence components and 305 proposed families. | [Count audit](results/ml/checkpoint18_litraj_count_reconciliation.json), [families](results/ml/checkpoint18_structural_family_proposal.csv); the nine-structure gap is unresolved; proposed groups are not labeled mobility samples. |
| Atomic paths and energies | Verified parent indices/periodic offsets and 903,966 atomic increments; compared both electronic energy fields across 9,261 images. | [Geometry](results/ml/checkpoint18_path_geometry_integrity.csv), [energy conventions](results/ml/checkpoint18_litraj_energy_reference_summary.json); 303 forward barriers differ by >10 meV; convergence/motion flags retained. |
| Phase and MP linkage | Matched full experimental coordinates for Pmn2₁ Li₂MnSiO₄ (`mp-559240`) and the non-cathode nitride backup; recovered 180 exact MP endpoint-ID links. | [Candidates](results/ml/checkpoint18_cathode_pilot_candidates.csv), [MP crosswalk](results/ml/checkpoint18_mp_electrode_identity_crosswalk.csv); parent evidence does not prove vacancy-SOC stability; formula-only transfers rejected. |
| Periodic networks | Enumerated sites, image-distinct events, reverse edges, symmetry/cutoff sensitivity and exact winding lattices. The preferred 4.5 Å graph has six proposed hop orbits, four unarchived. | [Network registry](results/ml/checkpoint18_complete_network_registry.csv), [missing paths](results/ml/checkpoint18_missing_path_manifest.csv); source-cell archive subset has rank zero and no accepted rates. |
| Input proposals | Prepared vacancy configurations, missing-path linear/IDPP initializers, vacancy-class inputs, magnetic seeds and commensurate cell-shape controls. | [Input index](results/ml/checkpoint18_artifact_index.md); all unrelaxed and energy-free. One IDPP path worsens minimum pair separation; no claimed physical improvement. |
| Calculation plan | Built 103 conditional requests (36 cathode, 20 nitride, 47 phosphate); corrected common-cell ancestry for all 94 downstream requests. | [Dependencies](results/ml/checkpoint18_calculation_manifest.csv); 21 conditional full Hessians imply 31,284 unreduced displaced-force evaluations at two sizes; no jobs or hardware-time estimate. |
| TST and phonons | Added explicit frequency units, mass weighting, zero/unstable-mode checks, classical/quantum harmonic options, full force-grid assembly and global free-energy balance. | Expand the physics log below. Accepted material spectra/prefactors remain unavailable; no universal attempt frequency. |
| KMC and independent solvers | Added exclusion/current normalization, finite-time and periodic Poisson references, field-response checks, compensated clock v2 and event-resolution guard v3. | [Physics log](results/ml/checkpoint18_physics_change_log.md); software verification is not a material prediction. |
| Synthetic validation | Completed five cohorts with 1,624 disjoint seed IDs and 1,978,339,343 events. Preserved unfavorable intervals, the 53-run failed clock-v1 cohort and deterministic replay separately. | [Progress/evidence](results/ml/checkpoint18_progress.md); repeated blocking and replay do not add independent samples; no real labels created. |
| Structural features | Prepared 867 representative endpoint structures, a registry of 85 variables and 27 proposed combined inputs; audited all 3,362 endpoints. Corrected tied-neighbor angular shape for 28 representatives. | [Registry](results/ml/checkpoint18_mobility_feature_registry.csv), [invariance](results/ml/checkpoint18_descriptor_invariance_full_summary.json); zero primary failures in 104,280 equivalent-representation comparisons. |
| Missingness and leakage | Kept strict equilibrium-network features missing; excluded target barriers, saddles, spectra, rates, KMC results and identifiers. Kept three optional electronic definitions and 63 unavailable entries separate. | [Availability](results/ml/checkpoint18_feature_availability.csv), [exclusions](results/ml/checkpoint18_feature_leakage_classification.csv), [optional electronic block](results/ml/checkpoint18_optional_electronic_registry.csv). |
| Dataset and handoff | Defined 21 planned phase/SOC/T rows for seven candidate/alternative phases, with configuration/physical-model fields and individual readiness notes. | [Dataset](results/ml/checkpoint18_dft_mobility_feature_dataset.csv), [seven notes](results/ml/checkpoint18_candidate_target_readiness_manifest.csv); **zero accepted mobility labels and zero labeled cathode families**. |
| Future modeling design | Prepared grouped median/Ridge/XGBoost comparisons, ablations, paired equal-family errors and conditional family bootstrap behind a disabled fitting flag. | [Feature/validation contract](results/ml/checkpoint18_feature_set_manifest.json); no model or actual fold assignments; <10 independent labeled families blocks training, ≥30 preferred. |
| Literature | Preserved/classified 1,030 raw identifiers; accumulated 119 distinct metadata-verified DOIs using small validated batches. Reviewed eight external context records and audited a primary paper's rate arithmetic. | [Reference audit](results/ml/checkpoint18_reference_audit.csv), [claim evidence](references/checkpoint18/citation_evidence_matrix_v18.csv); metadata is not full-text verification; zero conversion-ready blind mobility holdouts. |
| Figures and reproduction | Added four UIUC navy/orange figure sets (PDF/PNG/SVG/captions), 204 passing transport tests and an archive-free 62-input notebook review closure. | [Figure QA](results/ml/checkpoint18_figure_QA.json), [tests](results/ml/checkpoint18_transport_test_results.json), [runtime inputs](results/ml/checkpoint18_review_input_manifest.json). |

</details>

**Documentation follow-up (2026-11-30).** Added this consolidated log, embedded
the detailed physics implementation record, and included every CP18 artifact
path in the expandable appendix. The builder reproduces these additions.
The original completed notebook and verification records are preserved as
immutable `.snapshot` copies under
`results/ml/checkpoint18_sources/notebook_before_documentation_revision/`.
This follow-up changes Markdown/documentation and verification metadata only;
the original 14 code-cell sources, scientific tables and transport modules are
unchanged. Clean-kernel and isolated execution records are refreshed separately
from the original approximately eight-hour sprint timing.

**Decision remains `NOT_READY_TARGET_GENERATION_INCOMPLETE`.** Before modeling,
accept a coherent phase/vacancy/electronic protocol, stable states and saddles,
converged spectra and a justified complete rate network; generate mobility with
correct physical carrier normalization and uncertainty; then meet the independent
family gate. The [staged pilot brief](results/ml/checkpoint18_first_pilot_execution_brief.md)
specifies the smallest next physical package. No ML fitting or DFT is run here.
'''
    physics = (R / 'checkpoint18_physics_change_log.md').read_text()
    detailed = ('<details>\n<summary><strong>Detailed physics changes and versioned corrections</strong></summary>\n\n'
                + physics.replace('# Checkpoint 18 physics implementation changes',
                                  '### Physics implementation record', 1)
                + '\n</details>')
    return summary.strip(), detailed


def inventory():
    groups = {}
    for p in artifacts():
        name = str(p.relative_to(ROOT))
        if 'notebook_before_documentation_revision/' in name:
            group = 'Preserved evidence before this documentation follow-up'
        elif name.startswith('src/'):
            group = 'Versioned physics and future-interface source modules'
        elif name.startswith('tests/'):
            group = 'Transport and interface tests'
        elif name.startswith('references/'):
            group = 'Reference audit, metadata batches and claim evidence'
        elif '/figures/' in name:
            group = 'UIUC figures and captions'
        elif 'checkpoint18_sources/' in name:
            group = 'Source evidence, previous versions and unrelaxed input proposals'
        elif p.suffix == '.py':
            group = 'Reproducible preparation scripts'
        elif p.suffix == '.csv':
            group = 'Derived data, audits and readiness tables'
        elif p.suffix == '.json':
            group = 'Provenance, validation and execution records'
        else:
            group = 'Notebook, reports and review documentation'
        groups.setdefault(group, []).append(name)
    text = ['## Complete Checkpoint 18 artifact inventory',
            'This build-time inventory lists every CP18 file, including supporting '
            'tables, scripts, tests and preserved versions. Expand a category to '
            'review its paths. Current file hashes are in '
            '[the run manifest](results/ml/checkpoint18_run_manifest.json); '
            'they are not embedded here to avoid a notebook/self-hash cycle. '
            'Links to supplemental files require the full repository; the '
            'isolated 62-input copy verifies executable review only.']
    for group, names in sorted(groups.items()):
        text.append(f'<details>\n<summary><strong>{group} ({len(names)} files)</strong></summary>\n')
        text.extend(f'- [{name}]({name})' for name in names)
        text.append('\n</details>')
    return '\n\n'.join(text)


def validate():
    verify()
    record = json.loads(RECORD.read_text())
    nb = nbformat.read(NOTEBOOK, as_version=4)
    if code_hashes(nb) != record['original_code_cell_sha256']:
        raise ValueError('Documentation revision changed a code-cell source')
    markdown = '\n'.join(c.source for c in nb.cells if c.cell_type == 'markdown')
    missing = [str(p.relative_to(ROOT)) for p in artifacts()
               if f']({p.relative_to(ROOT)})' not in markdown]
    if missing:
        raise ValueError('Notebook inventory omits artifacts: ' + str(missing))
    if 'Detailed physics changes and versioned corrections' not in markdown:
        raise ValueError('Detailed physics log missing')
    for name, meta in record['preserved_files'].items():
        if sha(ROOT / meta['snapshot']) != meta['sha256']:
            raise ValueError('Original completion evidence changed: ' + name)
    original = json.loads((ROOT / record['preserved_files'][
        'results/ml/checkpoint18_run_manifest.json']['snapshot']).read_text())
    allowed = {'Checkpoint18_Complete_Network_Preparation.ipynb'} | {
        'results/ml/' + name for name in [
            'checkpoint18_build_notebook.py', 'checkpoint18_notebook_execution.json',
            'checkpoint18_isolated_review_execution.json', 'checkpoint18_final_verification.json',
            'checkpoint18_format_integrity.json', 'checkpoint18_verify_artifacts.py',
            'checkpoint18_workflow_catalog.py', 'checkpoint18_workflow_manifest.json',
            'checkpoint18_artifact_index.md', 'checkpoint18_progress.md',
            'checkpoint18_run_manifest.json', 'Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md']}
    changed = {name: {'before_sha256': meta['sha256'], 'after_sha256': sha(ROOT / name)}
               for name, meta in original['output_artifacts'].items()
               if sha(ROOT / name) != meta['sha256']}
    if set(changed) - allowed:
        raise ValueError('Non-documentation sprint output changed: ' + str(set(changed) - allowed))
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() != record['baseline_commit']:
        raise ValueError('Documentation checkout commit changed')
    tracked = set(subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT,text=True).splitlines())
    if tracked - allowed:
        raise ValueError('Tracked non-documentation file changed: ' + str(tracked - allowed))
    record.update(status='verified', checked_UTC=datetime.now(timezone.utc).isoformat(),
        code_cell_sources_unchanged=True, code_cells=len(code_hashes(nb)),
        artifact_paths_documented=len(artifacts()),
        notebook_sha256=sha(NOTEBOOK), historical_inputs_unchanged=692,
        changed_original_artifacts=changed,
        permitted_documentation_paths=sorted(allowed),
        original_sprint_outputs_unchanged=len(original['output_artifacts']) - len(changed),
        scientific_output_changes=0)
    RECORD.write_text(json.dumps(record, indent=2) + '\n')
    print('Notebook documentation verified:', record['artifact_paths_documented'],
          'artifact paths; original 14 code cells unchanged.')


def refresh_manifest():
    validate()
    record = json.loads(RECORD.read_text())
    m = json.loads((R / 'checkpoint18_run_manifest.json').read_text())
    for key, name in [('notebook', 'checkpoint18_notebook_execution.json'),
                      ('isolated_archive_free_review', 'checkpoint18_isolated_review_execution.json'),
                      ('final_verification', 'checkpoint18_final_verification.json')]:
        m['physics_validation'][key] = json.loads((R / name).read_text())
    if m['physics_validation']['final_verification']['status'] != 'passed':
        raise ValueError('Final verification must pass before refreshing the inventory')
    if any(m['physics_validation'][key]['notebook_sha256'] != sha(NOTEBOOK)
           for key in ['notebook', 'isolated_archive_free_review']):
        raise ValueError('Execute both clean notebook checks before refreshing')
    if (m['generated_UTC'] != record['original_sprint_generated_UTC'] or
            m['elapsed_wall_hours'] != record['original_sprint_elapsed_wall_hours']):
        raise ValueError('Original sprint timing must remain unchanged')
    m['post_sprint_documentation_revision'] = record
    m['output_inventory_refreshed_UTC'] = datetime.now(timezone.utc).isoformat()
    m['output_artifacts'] = {str(p.relative_to(ROOT)): {'sha256': sha(p), 'bytes': p.stat().st_size}
                             for p in artifacts() if p.name != 'checkpoint18_run_manifest.json'}
    (R / 'checkpoint18_run_manifest.json').write_text(json.dumps(m, indent=2, allow_nan=False) + '\n')
    verify()
    print('Refreshed output hashes and notebook evidence; original sprint timing retained.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['snapshot', 'validate', 'refresh-manifest'])
    args = parser.parse_args()
    {'snapshot': snapshot, 'validate': validate, 'refresh-manifest': refresh_manifest}[args.action]()
