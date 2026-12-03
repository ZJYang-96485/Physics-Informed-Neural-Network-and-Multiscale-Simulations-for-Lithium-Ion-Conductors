"""Build a concise executed-review source; transport cases are never rerun here."""
import sys,json,textwrap
sys.dont_write_bytecode=True
import nbformat as nbf
from preflight import OUT

def main():
    nb=nbf.v4.new_notebook();cells=[]
    def md(s):cells.append(nbf.v4.new_markdown_cell(textwrap.dedent(s).strip()))
    def code(s):cells.append(nbf.v4.new_code_cell(textwrap.dedent(s).strip()))
    md(r'''
    # Checkpoint 22C · Larger-volume RVE qualification
    **Senior design review · December 2, 2026 · UIUC colors**

    Can the existing NLR NMC532 1-UNCAL image support a representative normalized pore-transport value?
    This notebook reviews all saved calculations, independently checks the decision metrics and documents the changes made in 22C. It does not launch new solves or train models.

    **Result: NO-GO — representative-volume qualification not achieved.** Numerical acceptance succeeds, but individual size convergence, spatial consistency and CBD reconstruction robustness do not all pass. The image is also thinner than the nominal coating.
    ''')
    code('''
    from pathlib import Path
    import json, sys
    import numpy as np
    import pandas as pd
    from IPython.display import display, Markdown, Image
    HERE = Path.cwd()
    if not (HERE / 'scientific_summary.json').exists():
        HERE = HERE / 'results/ml/Checkpoint22/22C_RVE_Qualification'
    sys.path.insert(0, str(HERE))
    from preflight import verify, sha
    baseline = verify()  # Fresh baseline; no historical HEAD assertion is called.
    summary = json.loads((HERE / 'scientific_summary.json').read_text())
    protocol = json.loads((HERE / 'RVE_protocol_v1.json').read_text())
    raw = pd.read_csv(HERE / 'per_ROI_transport_results.csv')
    gates = pd.read_csv(HERE / 'RVE_acceptance_gates.csv')
    def figure(name):
        display(Image(filename=str(HERE / 'figures' / (name + '.png'))))
        display(Markdown((HERE / 'figures' / (name + '_caption.md')).read_text()))
    display(pd.Series({k: summary[k] for k in ['decision', 'attempted_cases', 'accepted_cases',
        'rejected_attempted_cases', 'not_attempted_cases', 'independent_specimens', 'new_ML_training_rows']}))
    assert len(raw) == 132 and raw.accepted.all()
    ''')
    md(r'''
    ## Physical quantity and solver
    For assigned pore voxels, solve steady diffusion, $\nabla\!\cdot(k\nabla c)=0$, with $k=1$ in pore and $k=0$ in impermeable AM/CBD. Opposing normal faces have a unit normalized concentration difference; primary transverse faces are insulating.

    $$f_\alpha=\frac{D_{\mathrm{eff},\alpha}}{D_0}
      =\frac{Q_\alpha L_\alpha}{A_{\mathrm{total}}\Delta c},\qquad
      \tau_\alpha=\frac{\epsilon_{\mathrm{accessible}}}{f_\alpha}.$$

    Here $Q$ is the integrated normalized flux and $A_{\mathrm{total}}$ includes all phases. No absolute $D_0$ is assigned. This is neither measured ionic conductivity nor solid-state Li mobility.

    The original 22B conservative finite-volume solver, harmonic face conductances, half-cell reservoirs and CG/Jacobi implementation are reused unchanged. All 20 existing analytical tests pass. Physical bounds, conservation and energy consistency are checked separately from CG termination.
    ''')
    md('''
    ## Frozen sampling design
    Eight predetermined octants contain nested 96³, 112³ and 126³ native ROIs. The largest cubes tile the complete 252³ image, but eight separately reservoir-driven solves do not equal a coupled full-image solve. These are spatial blocks of **one specimen**, not eight independent electrodes.

    The 0.398 µm voxel spacing gives ROI sides 38.208, 44.576 and 50.148 µm. The source extends 100.296 µm through thickness, versus the nominal 160 µm coating. The unrelated binary pore-plus-CBD crop is excluded.
    ''')
    code('''
    for name, digest in protocol['preregistration_file_hashes'].items():
        assert sha(HERE / name) == digest
    assert pd.to_datetime(protocol['frozen_UTC']) < pd.to_datetime(raw.attempt_started_UTC).min()
    assert protocol['native_ROI_sizes'] == [96, 112, 126]
    display(pd.read_csv(HERE / 'roi_sampling_manifest.csv')[
        ['octant','size_vox','side_um','origin_z','origin_y','origin_x']])
    figure('CP22C_01_octant_sampling')
    ''')
    md(r'''
    ## Individual size convergence
    For every block and direction, require
    $\delta_{\mathrm{size}}=|f_{126}-f_{112}|/\max(|f_{126}|,|f_{112}|)\leq0.05$.
    The 96→112 trend is also retained. A stable mean cannot replace the 24 individual largest-size checks.
    ''')
    code('''
    convergence = pd.read_csv(HERE / 'ROI_size_convergence_summary.csv')
    delta = abs(convergence.f_large - convergence.f_small) / np.maximum(
        abs(convergence.f_large), abs(convergence.f_small))
    assert np.allclose(delta, convergence.delta_size)
    largest_pair = convergence[convergence.promotion_pair]
    display(Markdown(f"**{int(largest_pair.passed.sum())}/24 pass; {int((~largest_pair.passed).sum())}/24 fail.**"))
    display((100 * largest_pair.pivot(index='octant', columns='axis', values='delta_size')).round(2))
    figure('CP22C_02_transport_vs_ROI_size')
    ''')
    md(r'''
    ## Spatial heterogeneity
    Largest-block spatial consistency requires $\delta_{\mathrm{location}}=(f_{\max}-f_{\min})/f_{\max}\leq0.05$ in every direction. SD uses ddof = 1 and CV = SD/mean. These are descriptive image-level statistics; no independent-specimen confidence interval is calculated.
    ''')
    code('''
    spatial = pd.read_csv(HERE / 'spatial_block_summary.csv')
    largest = spatial[(spatial.stage == 'primary') & (spatial.size_vox == 126)].set_index('axis').loc[['z','y','x']]
    display(largest[['n_planned','n_accepted','mean','median','standard_deviation',
        'coefficient_of_variation','minimum','maximum','relative_range','location_gate_pass']].round(4))
    assert np.allclose(largest.relative_range, (largest.maximum-largest.minimum)/largest.maximum)
    assert not largest.location_gate_pass.any()
    display(pd.read_csv(HERE / 'historical_and_matched_size_context.csv').round(4))
    figure('CP22C_03_spatial_distribution')
    ''')
    md('''
    Within-22C trends compare the same eight octant centers. The 22B 72³ three-location result is historical context, not a matched control. Larger cubes reduce the matched spatial spread, but it remains well above 5%. No block mean is promoted as an RVE coefficient.

    ## Paired CBD reconstruction
    Compare omega = 0.01 and 0.99 on exactly registered ROIs with bitwise-identical AM masks. Both pore/CBD arrangement and pore fraction change, so the full transport difference cannot be attributed solely to CBD placement. The reconstructions are numerical scenarios, not experimental CBD ground truth, and are kept separate.
    ''')
    code('''
    cbd = pd.read_csv(HERE / 'paired_CBD_reconstruction_comparison.csv')
    assert cbd.same_registered_ROI.all() and cbd.both_numerically_accepted.all()
    assert np.allclose(cbd.reference_AM_fraction, cbd.comparison_AM_fraction)
    assert np.allclose(cbd.symmetric_relative_difference,
        abs(cbd.f_w001_insulating-cbd.f_comparison)/np.maximum(abs(cbd.f_w001_insulating),abs(cbd.f_comparison)))
    # Rename only in memory: pandas aggregation can confuse a column named 'axis'
    # with its internal axis attribute. Original scientific CSVs stay unchanged.
    display(cbd.rename(columns={'axis':'direction'}).groupby('direction')[
        ['relative_change_vs_w001','symmetric_relative_difference']].agg(['min','median','max']).round(4))
    figure('CP22C_04_paired_CBD')
    ''')
    md('''
    ## Boundary and segmentation sensitivity
    Periodic **transverse** boundaries retain the normal reservoirs. This is a finite-domain sensitivity test, not a full-periodic homogenization corrector. Robustness uses the same symmetric relative difference and 5% limit.

    Twelve optional segmentation cases were permitted after primary numerical acceptance and a remaining-budget check. Opposing octants O000/O111 undergo one-voxel 6-neighbor pore occlusion or dilation restricted to non-AM. These are deterministic 398 nm stress scenarios, not calibrated uncertainty intervals.
    ''')
    code('''
    bc = pd.read_csv(HERE / 'boundary_condition_sensitivity_summary.csv')
    seg = pd.read_csv(HERE / 'segmentation_sensitivity_results.csv')
    display(bc.groupby('axis').symmetric_relative_difference.agg(['min','median','max']).round(4))
    assert bc.robustness_pass.all()
    display(seg[['octant','axis','scenario','reference_factor','scenario_factor',
        'relative_change','AM_dilation_voxels','status']].round(4))
    assert (seg.AM_dilation_voxels == 0).all() and seg.both_numerically_accepted.all()
    figure('CP22C_05_boundary_sensitivity')
    ''')
    md('''
    ## Acceptance and decision
    The 5% thresholds were frozen before transport as project decision rules; they are not universal material constants. Numerical acceptance, size convergence, spatial consistency, boundary robustness, reconstruction robustness and full-coating coverage are distinct evidence levels.
    ''')
    code('''
    display(gates)
    assert gates.passed.tolist() == [True, False, False, True, False, False]
    assert summary['decision'].startswith('NO-GO')
    figure('CP22C_06_RVE_acceptance_dashboard')
    ''')
    md('''
    ## Resources, verification and changes made
    The study used 132 isolated, single-threaded workers with unchanged 22B FVM code. Guards enforce 1.5 million unknowns, 3,000 iterations, 90 seconds per worker, a 1,800-second cumulative worker-wall budget and a live 50%-of-available-RAM limit. Time charges include startup/source reads and persist on resume; completed attempts are not repeated.

    New in 22C: fresh current-HEAD preservation baseline; frozen source and eight-octant manifests; larger-size primary solves; exact paired CBD and BC sensitivity; gated segmentation stress; incremental result/resource logs; independent saved-result checks; six figures; eight reports; this executed review notebook; source/output hashes and final preservation verification. Completed-study resume handling was hardened after the run; a no-op check proves that no cases, result files or time charges change. A display-only pandas aggregation issue in the first notebook execution was fixed with an in-memory column rename; source CSVs and physical results were unaffected. No CP17–22B artifact was changed. No downloads, package installation, model training, atomic/MD/PFM jobs, commit or push occurred.
    ''')
    code('''
    analytical = json.loads((HERE / 'analytical_test_results.json').read_text())
    integration = json.loads((HERE / 'qualification_test_results.json').read_text())
    state = json.loads((HERE / 'run_state.json').read_text())
    memory = pd.read_csv(HERE / 'resource_memory_log.csv')
    display(pd.Series({'analytical_tests': analytical['tests'], 'analytical_pass': analytical['successful'],
        'integration_tests': integration['tests'], 'integration_pass': integration['successful'],
        'charged_worker_wall_seconds': state['charged_wall_seconds'],
        'solver_reported_seconds': summary['solver_reported_seconds'],
        'peak_worker_RSS_GiB': memory.peak_worker_RSS_bytes.max()/2**30,
        'maximum_memory_fraction': memory.max_estimated_or_sampled_fraction.max(),
        'protected_previous_files': len(baseline['files'])}))
    assert analytical['successful'] and integration['successful']
    assert state['charged_wall_seconds'] <= 1800
    assert memory.max_estimated_or_sampled_fraction.max() <= .5
    assert summary['new_ML_training_rows'] == 0
    resume = json.loads((HERE / 'resume_verification.json').read_text())
    assert resume['successful'] and resume['additional_attempts'] == 0 and resume['files_changed'] == 0
    verify()
    ''')
    md('''
    ## Design implication and handoff
    Retain these calculations as **local, reconstruction-conditioned pore-transport evidence**. Do not add the octants as eight independent ML labels or join this NMC532 specimen to unmatched NMC811/Li2MnSiO4 atomic records. A whole-electrode value still needs broader verified through-thickness and independent-specimen coverage, controlled CBD/saturation assumptions, matched electrolyte properties and physical transport validation.

    **Recommended next experiment:** source-registered through-thickness tomography and matched transport measurements, with independent constraints on CBD morphology/permeability and wetting. A future coupled larger-domain calculation needs a separate resource/validation plan.

    **22D should proceed independently:** improve existing atomic XGBoost/AIGINN representations and held-out chemistry/source generalization, retaining label/feature contracts and baseline comparisons. No 22D work is executed here. Stop for review.

    ## Reproduction and references
    [README](README.md) lists offline commands. [Executive report](Checkpoint22C_Executive_Report.md), [decision](Checkpoint22C_Go_NoGo_Decision.md), `execution_summary.json` and the input/artifact manifests give the complete handoff. No physical calculation is rerun by this notebook.

    - [DOE/NLR Battery Microstructure Library](https://www.nlr.gov/transportation/battery-microstructure-library-data). Existing paired 1-UNCAL sources; original notice retained.
    - [Usseglio-Viretta et al., 2018](https://doi.org/10.1149/2.0731814jes). Microstructure/CBD reconstruction context.
    - [Cooper et al., 2016, TauFactor](https://doi.org/10.1016/j.softx.2016.09.002). Normalized voxel-domain transport context; our solver is the existing 22B implementation.
    - [Usseglio-Viretta et al., 2025](https://doi.org/10.1149/1945-7111/adee50). Parameter versus electrochemical representativity. Its domain sizes and operating conditions are not imported as our thresholds.
    ''')
    nb.cells=cells;nb.metadata=dict(kernelspec=dict(display_name='Python (project .venv)',language='python',name='cp22c'),language_info=dict(name='python'))
    nbf.validate(nb);nbf.write(nb,OUT/'Checkpoint22C_RVE_Qualification.ipynb')
    print('Built',len(cells),'review cells')
if __name__=='__main__':main()
