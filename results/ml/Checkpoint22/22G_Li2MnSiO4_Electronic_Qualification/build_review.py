"""Nine requested reports,UIUC review figures and a review-only notebook."""
import os,sys,json,argparse
from pathlib import Path
OUT=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'runtime/matplotlib'))
os.environ.setdefault('IPYTHONDIR',str(OUT/'runtime/ipython'))
os.environ.setdefault('JUPYTER_RUNTIME_DIR',str(OUT/'runtime/jupyter'))
os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import nbformat as nbf
from pymatgen.core import Structure
from common import ROOT,F,dump,now
NAVY='#13294B';ORANGE='#E84A27';GREY='#707372'
def csv(n):return pd.read_csv(OUT/n)
def js(n):return json.loads((OUT/n).read_text())
def table(d):return d.to_markdown(index=False)
def report(name,title,text):
    (OUT/f'Checkpoint22G_{name}.md').write_text('# Checkpoint 22G — '+title+'\n\n'+text.strip()+'\n')
def figure(fig,name,caption):
    (OUT/'figures').mkdir(exist_ok=True)
    for suffix in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{suffix}',dpi=300,bbox_inches='tight',facecolor='white')
    plt.close(fig);(OUT/'figures'/f'{name}_caption.md').write_text(caption+'\n')

def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':NAVY,'axes.labelcolor':NAVY,
      'axes.titlecolor':NAVY,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    initial=Structure.from_dict(js('structures/vacancy5_IS127_unrelaxed.json'))
    final=Structure.from_dict(js('structures/vacancy3_FS127_unrelaxed.json'))
    summary=js('structure_preparation_summary.json');k=summary['moving_endpoint_atom_index']
    li=np.array([x.specie.symbol=='Li' for x in initial]);coords=initial.cart_coords[li]
    fig=plt.figure(figsize=(7.4,5.6));ax=fig.add_subplot(111,projection='3d')
    fig.subplots_adjust(left=.02,right=.98,bottom=.20,top=.90)
    ax.scatter(*coords.T,s=24,color=NAVY,alpha=.65,depthshade=False)
    start=initial.cart_coords[k];end=final.cart_coords[k]
    ax.scatter(*start,s=85,color=ORANGE,depthshade=False,zorder=5)
    ax.scatter(*end,s=105,facecolor='none',edgecolor=ORANGE,linewidth=1.7,depthshade=False,zorder=5)
    delta=end-start;ax.quiver(*start,*delta,color=ORANGE,arrow_length_ratio=.18,lw=2)
    ax.text(*(start+[.2,.1,.4]),'Li 3',fontsize=10,color=ORANGE)
    ax.text(*(end+[.2,.1,.4]),'Vacancy 5',fontsize=10,color=ORANGE)
    ax.set(xlabel='x (Å)',ylabel='y (Å)',zlabel='z (Å)',
           title='Unrelaxed 127-atom reference: Li 3 → 5')
    ax.set(xlim=(0,initial.lattice.a),ylim=(0,initial.lattice.b),zlim=(0,initial.lattice.c),
           xticks=[0,5,10],yticks=[0,5,10],zticks=[0,4,8,12])
    ax.set_box_aspect(initial.lattice.abc);ax.view_init(elev=22,azim=-60)
    fig.legend(handles=[Line2D([],[],marker='o',ls='',color=NAVY,label='31 Li ions; host atoms omitted'),
       Line2D([],[],marker='o',ls='',color=ORANGE,label='Proposed moving Li / vacant destination')],
       loc='lower center',bbox_to_anchor=(.5,.025),frameon=False,fontsize=9)
    figure(fig,'CP22G_01_endpoint_geometry',
      'Geometric preparation only, using the 2 × 2 × 1 supercell of the 32-atom mp-559240 parent. The initial vacancy is native site 5; one Li retains its atom identity while moving from native site 3 to 5 with explicit image (0,0,0). The vacancy moves oppositely. Only Li positions are drawn; Mn/Si/O coordinates remain in the structure JSONs and atom maps. These are unrelaxed candidate structures, not two accepted basins or a calculated pathway. Source: preserved CP18 parent and CP21 path identity; CP22G reconstruction and common centered-archive mapping.')
    pp=csv('QE_pseudopotential_candidate_registry.csv');x=np.arange(len(pp));w=.34
    fig,ax=plt.subplots(figsize=(8.4,3.8),layout='constrained')
    a=ax.bar(x-w/2,pp.recommended_ecutwfc_Ry,w,color=NAVY,label='Wavefunctions')
    b=ax.bar(x+w/2,pp.recommended_ecutrho_Ry,w,color=ORANGE,label='Charge density')
    for bars in [a,b]:
        for r in bars:ax.text(r.get_x()+r.get_width()/2,r.get_height()+5,f'{r.get_height():.1f}',ha='center',va='bottom',fontsize=9)
    ax.set_xticks(x,[f'{r.element}\nPSlibrary {r.release}' for r in pp.itertuples()])
    ax.set(ylabel='Header-recommended cutoff (Ry)',ylim=(0,475),title='Public candidate metadata: cutoffs remain unqualified')
    ax.legend(frameon=False,ncol=2,loc='upper right');ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    figure(fig,'CP22G_02_QE_candidate_cutoffs',
      'Metadata from bounded prefixes of the official QE UPF candidates, not convergence results. All four candidates are scalar-relativistic PBE PAW; Mn is PS library release 0.3.1 and the other candidates 1.0.0. Suggested cutoffs are reported directly from PP_HEADER and are not accepted material-specific settings. No full UPF payload was stored or approved. Li semicore raises the wavefunction cutoff requirement and motivates transferability/resource review before an approved timing benchmark. Prefix/source hashes and exact filenames are recorded separately; prefix hashes are not full-file identities.')

def reports():
    g=js('structure_preparation_summary.json');basis=js('parent_basis_mapping.json');env=js('DFT_environment_manifest.json')
    q=js('QE_candidate_technical_feasibility.json');acc=js('convergence_acceptance_specification.json')
    pp=csv('QE_pseudopotential_candidate_registry.csv');refs=csv('literature_phase_protocol_registry.csv')
    decisions=pd.DataFrame([
      [1,'Converged 32-atom protocol?','No. No physical benchmark is authorized or executed.'],
      [2,'Competitive magnetic states?','Unknown. FM, ferrimagnetic and two AFM initializations are prepared; none has a new energy or final moment.'],
      [3,'Defensible chosen U?','No U selected. PBE control and Ueff 3/5 eV are review-only sensitivity candidates, not portable calibrated QE values.'],
      [4,'Electronically defined 127-atom vacancy?','Geometry and neutral-removal accounting are defined. The electronic solution is unobserved.'],
      [5,'Mn/O hole localization understood?','No. Formal oxidation hole only; four geometric Mn-localization candidates do not establish polarons.'],
      [6,'Independently stable IS and FS?','No. Two unrelaxed candidates are reconstructed; neither was independently relaxed.'],
      [7,'Compatible electronic branches?','Not established. No state energies, occupations, moments or charge/spin densities were calculated.'],
      [8,'First Li3-to-5 NEB ready?','NO-GO. Separate review remains mandatory even after future endpoint success.'],
      [9,'Additional work before NEB?','Qualified approved engine/PP cohort; timed 32-atom sequential convergence and seed/U study; common-cell IS/FS relaxation and state/basin checks.'],
      [10,'Next-stage resources?','WSL/GPU memory and storage, full PP cutoffs and measured SCF timings remain unverified here. No core/GPU-hour forecast. Future 8–10-hour window, hard 12-hour cap, starts only after approval.']],columns=['No.','Required decision','Answer'])
    report('Executive_Report','Electronic-state preparation and QE feasibility',f'''
**NO-GO for physical execution and NEB. The authorized preparation and feasibility work is complete; the electronic benchmark and endpoint relaxations are not executed.** The user explicitly confirmed that no authorized VASP/POTCAR/HPC allocation is available and prohibited physical calculations until an alternative protocol and all pseudopotentials are qualified and approved. No software was installed or full pseudopotential files stored. No physical jobs, model calculations, commits or pushes were run.

The actual starting HEAD is `e5ddad57a4ae8938768230bec01309da7751da81`, with a clean worktree. Changes are confined to CP22G. CP17–22F are preserved by a new byte baseline and final [preservation verification](preservation_verification.json).

**Structural progress:** the 32-atom MP parent, 16-atom experimental basis correspondence, 128-atom supercell and two 127-atom candidates were reconstructed. The experimental/MP volume-per-atom difference is {basis['MP_minus_experimental_volume_per_atom_percent']:.5f}%; these are prototype correspondences, not identical coordinates. Native Li indices 0–7 and Mn indices 8–11 are retained. Li 3→5 maps to supercell indices {g['source_full_supercell_index']}→{g['target_full_supercell_index']}, with moving endpoint atom {g['moving_endpoint_atom_index']}, image (0,0,0) and geometric length {g['explicit_hop_length_A']:.8f} Å. Both structures share 31 Li identities and atom order. A single centering translation and permutation matches both archived initializer endpoints to about 1.2e−8 Å; no archived energies entered this preparation.

**Protocol progress:** four CP18 magnetic seed classes are propagated to both endpoints, with separate QE same-element type aliases. Primary literature motivates PBE and PBE+U sensitivity, not one uniquely chosen U or Pmn21 magnetic ground state. The [frozen specification](frozen_DFT_protocol.json) explicitly leaves the selected engine, PP hashes, U, electron count and cutoffs unset. Proposed numerical acceptance criteria, mesh folding, sequential stages and stop conditions are recorded before any physical results.

**QE feasibility:** the user reports QE 7.6 at `~/q-e/bin/pw.x` on WSL2 with RTX 5080 and previously validated CUDA/NVHPC. This macOS session does not verify or access that installation. Its available carbon PP cannot describe Li2MnSiO4. Four official PBE PAW candidates have independently inspected public headers, but their full-file identities, orbital/test provenance, material convergence and execution approval remain missing. The candidate Li header recommends about 102.5 Ry for wavefunctions; this is a resource warning grounded in metadata, not a runtime estimate or selected cutoff. A QE cohort would remain separate from the archived VASP labels.

Seven literature records, four version-pinned QE documentation files, catalog pages, bounded PP-header evidence, exact site/atom maps, 12 seed-configuration proposals and an 11-stage conditional sequence are reviewable in the [executed notebook](Checkpoint22G_Review.ipynb). Actual convergence, energy/force, magnetic/polaron and resource tables are intentionally empty. Preparation time and checks are in [execution_summary.json](execution_summary.json), [verification_tests.json](verification_tests.json) and the provenance manifests.

Highest-value next step: qualify the four full UPF files and their published tests, audit the actual WSL build/resources, and review a separate QE benchmark protocol. Request approval only for that concrete bounded benchmark package. The future 4,572-force IS/FS/saddle Hessian estimate remains deferred, not an overnight job. Stop for review.
''')
    report('Literature_and_Phase_Protocol','Phase and literature constraints',r'''
**Pmn21 Li2MnSiO4 is a justified structural development candidate, but no dilute-vacancy electronic state or stable experimental SOC is established.** [Sato2012](https://doi.org/10.1107/S1600536812035040) supports the experimental parent used in the preserved 16-atom reconstruction. CP18's integer basis crosswalk and the new full-species mapping link it to the 32-atom MP prototype with about 4.05% volume-per-atom difference. Preserve the MP basis for the source migration network. A parent prototype or average electrode voltage is not a finite-SOC stability certificate.

[Bini et al.2013](https://doi.org/10.1038/srep03452) investigates phase mixtures, impurities and magnetic behavior. Antiferromagnetic transitions near 12 K and high-spin Mn(II) context motivate spin-polarized seeds; they do not determine one Pmn21 microscopic ordering or a room-temperature magnetic ensemble. The P21/n MAGNDATA1.78 structure is explicitly excluded as direct Pmn21 evidence.

[Kalantarian et al.2013](https://doi.org/10.1039/C2TA01363K) flags magnetic-state switching and delithiation-induced polymorphic changes. Its accessible abstract does not establish a numerical U. [Saracibar et al.2015](https://doi.org/10.1039/C4TA03367A), whose primary methods were downloaded and visually inspected, describes a Pmn21 host, many vacancy arrangements and coordination changes at deeper extraction. Its wording reports an effective U of 4 eV and J of 1 eV; the registry retains that wording rather than guessing an implementation or subtracting J again. Those high-extraction results are not observations of this Li1.9375 cell.

The [2017 bulk-strain/migration paper](https://doi.org/10.1039/C7RA03528D) explicitly reports Ueff = U−J = 5 eV. The [2021 bulk/surface paper](https://doi.org/10.1039/D1RA00642H) reports U = 3 eV selected through band-gap sensitivity. These support a bounded PBE control and 3/5 eV sensitivity proposal, not a single preferred U or numerical transfer across projector definitions. Full 2017/2021 PDFs were blocked on retrieval; primary indexed method text and its access limits are recorded. No missing run settings were inferred. [Fisher et al.2013](https://doi.org/10.1039/C3TA00111C) supplies classical defect-chemistry context, not DFT evidence of a localized Mn/O hole in the present supercell.

In simplified rotationally invariant DFT+U,

\[
E_U=\frac{U_{\rm eff}}{2}\sum_{I,\sigma}\mathrm{Tr}[n^{I\sigma}(1-n^{I\sigma})].
\]

The occupation matrices depend on the correlated orbitals/projectors and pseudopotentials. A VASP U number is therefore a sensitivity starting point, not an automatically equivalent QE parameter. No absolute total energy may be ranked across different U or PP cohorts. Retain within-cohort magnetic rankings and physical trend sensitivity; future linear-response U would need its own protocol and resource review. See [literature registry](literature_phase_protocol_registry.csv), [U registry](U_sensitivity_registry.csv) and version-pinned QE documentation under `sources/`.
''')
    ppdisplay=pp[['element','candidate_filename','ZVAL','recommended_ecutwfc_Ry','recommended_ecutrho_Ry']]
    report('DFT_Environment_and_Resource_Audit','Environment and alternative QE feasibility',f'''
**VASP is unavailable for authorized execution; QE is feasible in principle and unapproved for this material.** The [local audit](DFT_environment_manifest.json) found Open MPI 5.0.11, {env['physical_cpus']} physical CPU cores and {env['memory_bytes']/2**30:.0f} GiB memory on macOS arm64, with {env['storage_free_bytes']/2**30:.1f} GiB free at audit time. No VASP executable was found in PATH/bounded standard locations, no PP environment path or scheduler command/allocation was identified, and the user independently confirmed no authorized VASP/HPC bundle. Only SSH configuration metadata was inspected; no credentials or remote sessions were used. The archived ASE VASP driver has a placeholder PP path, nonspin source defaults and a NEB runner; it is not a usable installation and was not executed.

The user-reported WSL2 Ubuntu/QE 7.6/RTX 5080/NVHPC-CUDA environment is a separate machine context. `~/q-e/bin/pw.x` is retained literally as a reported WSL path and is not expanded on macOS. No WSL binary/hash, GPU memory, host memory, disk, MPI/build options or runtime was independently verified here. Carbon-only PP approval does not cover Li/Mn/Si/O. See [user constraints](user_execution_constraints.json).

**Candidate PP metadata, not an approved set:** official [PSlibrary catalog](https://pseudopotentials.quantum-espresso.org/legacy_tables/ps-library) pages verify scalar-relativistic PBE PAW candidates. At most 16 KiB per candidate was read from the exact linked public file, and only extracted metadata is retained. No full UPF files were stored; prefix hashes are not full-file SHA256s. Mn's release is 0.3.1; the others are 1.0.0. Consistent functional/type does not itself establish transferability or numerical equivalence.

{table(ppdisplay)}

These exact candidate valences imply **196 electrons for the 32-atom parent, 784 for the pristine 128-atom cell and 781 for the neutral 127-atom defect**. They are conditional metadata calculations; approved protocol NELECT remains unset. No electron count is derived from the carbon PP or guessed VASP valences. The odd defect count makes a forced zero spin population especially inappropriate without occupation analysis. No fixed total magnetization is proposed.

Li's semicore candidate recommends about 103 Ry wavefunction cutoff and the largest header density recommendation is about 410 Ry. These are atomic/header recommendations, not demonstrated material convergence. Review published tests and potentially softer catalog alternatives before locking the set. Do not promise that a 127-atom spin-polarized calculation fits the RTX 5080 or completes overnight. Actual timing and peak memory require a future approved small benchmark.

**QE 7.6 consistency:** four [version-pinned official documents](sources/QE76_retrieval_receipts.json) were byte-checked against Git blobs. Their Hubbard guide supports a collinear simplified-Dudarev route and an explicit projector choice. `ortho-atomic` is proposed for review, subject to actual Mn-3d orbitals and force/stress support; a generic example's U value is not evidence for this compound. Each Mn spin/localization alias must use the same PP identity and the same Hubbard correction. All aliases must be included in the Hubbard specification. No extra J/J0 is added to a Dudarev-Ueff proposal. PP/projector changes require a new cohort and renewed U assessment.

QE 7.6 accepts absolute starting moments when |value| ≥ 1 and requires different atomic-type aliases for opposite initial sublattices. `Mn1`/`Mn2` preserve the CP18 ±5 μB seeds using the same Mn PP. `starting_ns_eigenvalue` can seed orbital occupations but does not prove localization, and `Hubbard_occ` must not be mistaken for the total electron count. No O-hole input is justified before electronic evidence exists.

**Qualification still required before any physical run:** full UPF hashes and integrity; generation, ghost-state and published validation review; actual valence/orbital/projector checks; WSL binary/build/GPU/MPI/memory/disk audit; and explicit approval of this separate QE cohort. After approval, verify a small spin/PAW/+U case and CPU/GPU energy/force consistency, then time the 32-atom sequence. Only measured costs may authorize a larger next job. No change to VASP-trained labels or same-protocol claim is permitted.

The proposed overnight target is 8–10 active hours, hard stop 12 hours, subordinate to an actual approved allocation. It is **disabled**, since no physical calculation is currently authorized. Actual DFT core-hours, wall time, SCF iterations, ionic steps, GPU-hours and queue wait are zero/not observed as appropriate in the [resource log](resource_and_failure_log.json). No sleeping was used to simulate overnight activity.
''')
    report('Primary_Electronic_Benchmark','Frozen sequential benchmark preparation',f'''
**No pristine electronic benchmark was executed and no converged protocol is selected.** The [frozen review specification](frozen_DFT_protocol.json) and [11-stage plan](sequential_benchmark_plan.csv) separate proposed acceptance from actual results. The [run manifest](per_run_convergence_manifest.csv) and [energy/force summary](energy_force_summary.csv) contain schemas and zero result rows.

After full PP/protocol qualification and explicit approval: time one 32-atom spin-polarized case; establish PP-based wavefunction and density cutoffs; tighten SCF accuracy; compare reciprocal meshes; screen the four existing magnetic seeds within one cohort; perform bounded PBE/3/5 eV U sensitivity; then relax the selected parent under the coherent protocol. Do not run a Cartesian product of all parameters. If a state crossing occurs, rescreen relevant seeds rather than extrapolating one preferred ordering across U. All settings, histories, final energies/forces/moments, build versions and checksums must be retained.

Proposed acceptance, fixed before physical results: changes ≤1 meV/atom in energy and ≤0.001 eV/Å in forces under cutoff/mesh/SCF tightening; relative magnetic-energy precision ≤2 meV/formula unit; final parent force-vector maximum ≤0.005 eV/Å and proposed residual stress ≤1 kbar. These are scientific planning thresholds, not achieved values or a universal accuracy guarantee. Seed differences within 2 meV/FU or a larger measured uncertainty remain competitive. The lowest among four seeds is not a proven ground state.

QE's `conv_thr` is an extensive estimated SCF error in Ry, not VASP EDIFF. A proposed 1e−8→1e−9→1e−10 Ry sensitivity must be judged by actual energy, force and occupation stability. Proposed smearing sensitivity is 0.10/0.05/0.03 eV; fixed occupations require an independently observed insulating branch. No density cutoff ratio or copied 520 eV source setting is accepted without convergence. Both `ecutwfc` and `ecutrho` must be checked.

The [mesh proposals](kpoint_convergence_candidates.csv) use the MP basis and explicit reciprocal 2π/L convention: parent [4,4,2], [6,4,2], [6,6,2] fold to [2,2,2], [3,2,2], [3,3,2] for the 2×2×1 cell. All are Gamma-centered proposals, not selected k-points; dimensions along the replicated axes are even to preserve exact folding. Rebuild after accepted cell changes.

**Force acceptance detail:** QE 7.6's ionic criterion tests Cartesian components. To guarantee a vector norm of 0.005 eV/Å from a component-only bound, the conservative component target is 0.005/√3 = {acc['proposed_QE_force_component_target_eV_A']:.8f} eV/Å, or **{acc['proposed_QE_forc_conv_thr_Ry_bohr']:.9g} Ry/bohr**. Directly converting 0.005 eV/Å alone would allow a norm up to √3 times too large. A separate parser must always verify maximum atomic force norms, electronic convergence and state continuity; normal termination is insufficient. See [acceptance specification](convergence_acceptance_specification.json).
''')
    report('Magnetic_and_Polaron_Analysis','Prepared magnetic and localization branches',r'''
**No magnetic energy ordering, final moments or polaron assignment is observed.** The [seed registry](magnetic_seed_registry.csv) propagates CP18 FM, ferrimagnetic and two AFM trials to parent/IS/FS: 12 seed-configuration proposals, not 12 completed calculations. Parent Mn indices 8–11 retain the original four sign patterns and ±5 μB initialization. Expansion follows exact native-parent identity, giving 16 Mn per defect cell. No net magnetization is fixed and no P21/n magnetic order is transferred.

The [QE type map](QE_magnetic_type_mapping.csv) assigns short Mn1/Mn2 aliases for opposite starting spins. All aliases refer to the same elemental Mn PP and must receive the same U/projector treatment. A lower local starting moment and occupation-matrix perturbation may later probe a Mn-centered hole, but it is an initialization rather than evidence of Mn(III). The [candidate registry](hole_localization_candidate_registry.csv) identifies two nearest Mn geometrically for each vacancy endpoint; distances only rank initial trials. It does not certify their energetic or magnetic equivalence.

Bounded future screening: establish parent protocol/seeds first; independently relax both endpoints from a compatible branch; probe at most two nearby Mn-localization initializations per endpoint for the best parent seed if budget remains. Release artificial initialization constraints and examine whether distinct solutions survive. Symmetry-related geometric sites may split electronically. O-centered/mixed localization remains deferred until computed spin/charge/occupation evidence supports it; no arbitrary O U or oxidation label is assigned.

Require consistent changes in local moments, projected occupations/PDOS, charge/spin-density distribution and structural coordination. Bader or another charge partition alone cannot establish an oxidation state, and fractional DFT charges are not formal valences. Density-difference references must match cell, geometry/protocol and electron normalization; removing a Li valence cloud is not automatically an isolated hole density. Retain distinct converged magnetic/polaron basins as separate states until equivalence is demonstrated. [Actual state comparison](magnetic_polaron_state_comparison.csv) is empty.
''')
    report('Vacancy_Endpoint_Relaxation','Exact vacancy geometry without claimed relaxation',f'''
**Two geometrically verified 127-atom candidates are prepared; zero independent endpoint relaxations are completed.** The [configuration table](vacancy_configuration_table.csv) records Li31Mn16Si16O64, neutral Li removal, one formal oxidation hole and nominal vacancy fraction 1/32. Experimental SOC is null. No compensating background charge, charged-cell correction, arbitrary NELECT or localized Mn(III)/O-hole assignment is introduced.

The [128-site table](supercell_site_mapping.csv) retains every native index and integer replica translation. In the origin replica, native Li 3 and 5 are full supercell indices {g['source_full_supercell_index']} and {g['target_full_supercell_index']}. Initial vacancy is site 5; final vacancy is site 3. Remove the site-5 Li identity once, then place the same moving Li identity at site 5 in the final candidate. Both 127-atom JSONs therefore preserve exactly the same species, atom UID and atom order; all host atoms are unchanged. Atom {g['moving_endpoint_atom_index']} is the sole mover, with explicit image (0,0,0) and length {g['explicit_hop_length_A']:.8f} Å. The final occupied-site ID is distinct from the moving atom's origin identity. See [endpoint mapping](initial_final_endpoint_mapping.csv).

The archived source initializer is centered and permuted relative to this canonical supercell. A no-scaling full-species transformation on IS, applied unchanged to FS, matches both to about 1.2e−8 Å. [The crosswalk](archived_initializer_geometry_crosswalk.csv) records the common translation, permutation and source-member hash. This certifies geometric/path correspondence only. The archived relaxed NEB endpoints and five-image maxima remain initializer/profile diagnostics, not accepted independent minima or saddles.

The [coordination table](unrelaxed_coordination_diagnostics.csv) reports nearest oxygen distances and an explicitly geometric 2.8 Å neighbor count. These are not relaxed-state coordination changes, oxidation states or stability evidence. No endpoint final energy, force, moment, occupancy change, distortion or convergence result is fabricated.

After an approved parent cohort, rebuild the cell/site maps and relax IS and FS independently with identical PP/U/cutoff/mesh/SCF/smearing settings and one common fixed cell. Preserve all ionic/electronic histories. Check full vector-force convergence, electronic continuity, site occupancy and structural distortion; if budget allows, apply small symmetry-breaking perturbations and verify basin return. If only one finishes, retain asymmetric progress. If both collapse to one basin, do not call this a two-state mechanism.
''')
    report('Electronic_State_Consistency','Electronic-cohort and basin acceptance',r'''
**Electronic consistency is not established because no new electronic solutions exist.** A common structure, shared chemical formula or normal code termination cannot fill that gap. The frozen protocol leaves selected engine, actual PP identities/hashes, U, cutoffs, k-points, smearing and electron count unset. The independently inspected candidate-header electron counts are conditional; no approved NELECT has been selected.

For future comparisons, require one immutable protocol fingerprint over engine/version/build, four full PP hashes and valences, XC/U/projectors, spin/SOC treatment, wavefunction/density cutoffs, reciprocal mesh convention, occupations/smearing, SCF accuracy and common cell. Same elemental PP files must be used for all magnetic aliases. Report total energies relative only within compatible cohorts and compare differing stoichiometries only with explicit reservoirs/reference conventions. A new QE cohort cannot inherit the absolute energy zero, U calibration or physical qualification of the archived nonspin VASP source.

Each endpoint needs an identified state: atom/site map, charge/electron count, local moments, occupation matrices where available, spin/charge indicators and relaxed geometry. Unpredictable magnetic/polaron switching is state splitting or a failed branch, not an averaging opportunity. Zero-net initial AFM seeds do not impose zero final moment on the odd-electron neutral vacancy. Never infer a Mn(III) state from a single charge value.

Before migration review, establish two independently relaxed basins and their perturbation-return evidence. If distinct electronic solutions share the same vacancy location, expand the state registry. If a change of cell/protocol alters site identities or branch ordering, rebuild and requalify the endpoint pair. No energy difference or branch compatibility is reported from unrelaxed coordinate files. See [empty actual state results](magnetic_polaron_state_comparison.csv) and [sequential plan](sequential_benchmark_plan.csv).
''')
    report('NEB_Readiness_Decision','First directional NEB remains NO-GO',r'''
**Do not launch Li3-to-5 NEB.** The geometric edge, native indices, periodic image, common atom identities and centered source-initializer correspondence are verified. The missing prerequisites are an approved coherent electronic protocol, independently stable initial/final basins and compatible magnetic/polaron states.

A later review must establish the common accepted cell/PP/U/SCF/mesh cohort, preserved periodic edge and atom maps after relaxation, distinct stable endpoint basins, electronic-state continuity, image initialization without close overlaps, and explicit NEB optimizer/spring/tangent/climbing and convergence settings. It must define forward/reverse energetics from a common saddle rather than averaging incompatible states. The old five-image highest-energy structure is not a qualified saddle.

Even if future endpoint relaxations both pass, this checkpoint does not authorize automatic NEB. Full Hessians, Vineyard prefactors, KMC, collective diffusion, mobility, conductivity and phase-field solvers remain deferred. The 4,572 displaced-force evaluations for IS+FS+saddle two-size Hessians remain a conditional future resource count, not this checkpoint's work or an approved budget.
''')
    report('Go_NoGo_Decision','Ten final decisions',table(decisions)+'''

**Overall category: NO-GO.** Structural, crystallographic, literature, seed and alternative-engine feasibility preparation succeeded. No defensible converged electronic protocol or independently relaxed endpoint pair exists. This is distinct from a failed DFT job: no physical calculation was authorized or launched.

Review the [executed notebook](Checkpoint22G_Review.ipynb), [execution summary](execution_summary.json), [tests](verification_tests.json), [preservation verification](preservation_verification.json) and [artifact manifest](artifact_provenance_manifest.csv). Stop here before NEB, phonons or any physical benchmark.
''')

def notebook():
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md('''# Checkpoint 22G — Li₂MnSiO₄ electronic qualification preparation
**NO-GO for physical execution.** The user confirmed no authorized VASP/POTCAR/HPC setup and requested a separate QE feasibility audit. QE 7.6/RTX 5080 under WSL2 is user-reported and is not connected to this macOS session. No physical calculations are authorized until protocol and pseudopotentials are qualified and explicitly approved.

This executed notebook documents all new work: environment audit, parent/basis reconstruction, vacancy and atom maps, archive-centering verification, literature and U constraints, magnetic/QE aliases, bounded public PP-header metadata, frozen acceptance/sequence, figures and final decisions. CP17–22F remain unchanged. Read the [executive report](Checkpoint22G_Executive_Report.md) and [nine reports](README.md).'''),
      code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image, Markdown
P = Path.cwd()
def csv(n): return pd.read_csv(P / n)
def js(n): return json.loads((P / n).read_text())
env = js('DFT_environment_manifest.json')
display(pd.DataFrame([
 ['Current session', env['platform']], ['Physical CPU cores', env['physical_cpus']],
 ['Local RAM (GiB)', env['memory_bytes'] / 2**30],
 ['Authorized VASP environment', env['authorized_DFT_environment']],
 ['User-reported alternative', 'QE 7.6 / WSL2 / RTX 5080; not verified here'],
 ['Physical runs executed', 0]
], columns=['Audit item', 'Finding']))
assert not js('user_execution_constraints.json')['physical_calculations_authorized_now']'''),
      md('''## Exact structural preparation
Use the 32-atom MP parent, with native Li 0–7 and Mn 8–11. The 16-atom Sato reconstruction has a different basis; the MP volume per atom is approximately 4.05% greater than the experimental value. The integer crosswalk and independently reproduced species permutation retain a prototype correspondence, not identical coordinates.

The 128-atom 2×2×1 supercell supplies both 127-atom Li₃₁Mn₁₆Si₁₆O₆₄ candidates. IS has vacancy 5; FS has vacancy 3. The same Li identity moves 3→5 with image (0,0,0), while all other atom identities and the common cell are retained. Geometry is unrelaxed; experimental SOC and electronic qualification remain unknown.'''),
      code('''g = js('structure_preparation_summary.json')
display(csv('vacancy_configuration_table.csv')[['configuration_id', 'vacancy_native_site', 'atom_count', 'Li_count', 'nominal_vacancy_fraction', 'independently_relaxed']])
display(csv('initial_final_endpoint_mapping.csv').query('is_moving_Li')[['endpoint_atom_index', 'atom_uid', 'IS_occupied_site_uid', 'FS_occupied_site_uid']])
display(csv('archived_initializer_geometry_crosswalk.csv')[['endpoint', 'mapped_max_periodic_residual_A', 'same_mapping_applied_to_both_endpoints', 'independent_stable_basin_verified']])
display(Image(filename=str(P / 'figures/CP22G_01_endpoint_geometry.png')))
display(Markdown((P / 'figures/CP22G_01_endpoint_geometry_caption.md').read_text()))'''),
      md('''## Literature, magnetic seeds and hole localization
Pmn2₁-specific literature is retained separately from P2₁/n magnetic evidence. Four CP18 collinear seeds are propagated by native identity to both defect cells. Two nearby Mn sites per endpoint are only geometry-ranked localization proposals. No final moments, occupations, charge/spin density or electronic energies exist; no Mn³⁺ or O-hole is assigned.

The [2017 primary methods](https://doi.org/10.1039/C7RA03528D) report Ueff=5 eV; the [2021 primary paper](https://doi.org/10.1039/D1RA00642H) uses U=3 eV after band-gap sensitivity. The [2015 methods](https://doi.org/10.1039/C4TA03367A) report “effective U” and J with implementation ambiguity preserved. These are sensitivity evidence, not a chosen QE U or a transferable VASP calibration.'''),
      code('''display(csv('literature_phase_protocol_registry.csv')[['reference_id', 'DOI', 'phase_scope', 'published_U_wording']])
seeds = csv('magnetic_seed_registry.csv')
display(seeds[['seed_id', 'configuration', 'seed_character', 'nominal_net_initial_moment_muB', 'executed']])
display(csv('hole_localization_candidate_registry.csv')[['configuration', 'proposal_id', 'endpoint_Mn_index', 'vacancy_distance_A', 'electronic_evidence_available']])'''),
      md(r'''## QE feasibility and consistent electron accounting
Official scalar-relativistic PBE PAW candidate headers are inspected and hashed as bounded metadata prefixes. Full UPF hashes, generation/transferability tests, Mn Hubbard orbitals, material convergence and explicit execution approval remain missing. No full UPF files were saved. The user-approved carbon pseudopotential is insufficient for this material.

For any *approved* valences, $N_e=31Z_{m Li}+16Z_{m Mn}+16Z_{m Si}+64Z_{m O}$ for the neutral defect. The inspected *candidate* headers give 781 electrons, but approved protocol NELECT remains unset. Neutral Li removal creates one formal oxidation hole; its Mn/O distribution is unobserved. The Dudarev correction depends on occupation projectors:
$$E_U=rac{U_{m eff}}{2}sum_{I,sigma}mathrm{Tr}[n^{Isigma}(1-n^{Isigma})].$$
QE Mn1/Mn2 aliases preserve opposite CP18 starting moments using the same Mn PP and U on every alias. No fixed final magnetization or occupation is imposed.'''),
      code('''pp = csv('QE_pseudopotential_candidate_registry.csv')
display(pp[['element', 'candidate_filename', 'ZVAL', 'recommended_ecutwfc_Ry', 'recommended_ecutrho_Ry', 'approved_for_execution']])
display(Image(filename=str(P / 'figures/CP22G_02_QE_candidate_cutoffs.png')))
display(Markdown((P / 'figures/CP22G_02_QE_candidate_cutoffs_caption.md').read_text()))
assert not pp.approved_for_execution.any()
assert js('frozen_DFT_protocol.json')['NELECT_defect127'] is None'''),
      md(r'''## Frozen acceptance and bounded future sequence
After PP/protocol qualification and explicit approval: short timing case → cutoff/density/SCF convergence → reciprocal-mesh sensitivity → four magnetic seeds → bounded U sensitivity → parent relaxation → independent IS and FS → electronic/basin checks → separate NEB review. No full parameter Cartesian sweep is planned. If the parent protocol fails, do not advance to the defect cell.

The final force-vector target remains 0.005 eV/Å. QE's component criterion needs a conservative $0.005/sqrt{3}$ eV/Å component bound plus an independent vector-norm acceptance check. `conv_thr` is an extensive estimated SCF error, not VASP EDIFF. Proposed energy/force/relative-state tolerances are planning criteria and have not been achieved.

An 8–10-hour active window and 12-hour hard cap are disabled until future approval and a measured resource budget. No physical jobs, phonons, NEB, mobility or model calculations ran.'''),
      code('''display(csv('kpoint_convergence_candidates.csv')[['parent_mesh_json', 'supercell_mesh_json', 'selected']])
display(csv('sequential_benchmark_plan.csv')[['stage_id', 'depends_on', 'purpose', 'physical_job_started']])
a = js('convergence_acceptance_specification.json')
print('Proposed QE component threshold (Ry/bohr):', a['proposed_QE_forc_conv_thr_Ry_bohr'])
actual = ['per_run_convergence_manifest.csv', 'energy_force_summary.csv', 'magnetic_polaron_state_comparison.csv', 'resource_usage.csv']
display(pd.DataFrame({'Actual result table': actual, 'Observed rows': [len(csv(n)) for n in actual]}))
assert all(csv(n).empty for n in actual)'''),
      md('''## Final decision and recorded changes
**NO-GO:** no converged electronic protocol, observed magnetic/polaron branch, independently stable endpoint pair or NEB approval. Structural/metadata preparation is not physical qualification.

New artifacts are confined to CP22G: reproducible audit/preparation scripts; four geometry JSONs; parent, basis, replica and endpoint maps; magnetic and QE alias proposals; U/literature/PP candidate registries; source receipts; frozen convergence/sequence specifications; empty actual-result tables; nine reports; two UIUC figures; this executed notebook; input/output hashes; and preservation checks. `raw_calculations/`, POTCAR and bulky restart files are ignored; reviewable CSVs and metadata remain visible to Git. No previous notebook or checkpoint was edited.

The remaining first-principles work is explicitly incomplete. The [ten final answers](Checkpoint22G_Go_NoGo_Decision.md), [execution summary](execution_summary.json), [verification tests](verification_tests.json) and [preservation report](preservation_verification.json) record what was done and what is still blocked. Stop for review.'''),
      code('''protocol = js('frozen_DFT_protocol.json')
assert protocol['selected_engine'] is None
assert not protocol['explicit_approval_for_physical_execution']
assert not g['NEB_ready']
print('0 physical runs; 0 model fits/predictions; no NEB/phonons/MD/KMC; no commit/push.')''')]
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python3 (review only)','language':'python'},
       'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22G','scope':'preparation and feasibility only'})
    nbf.write(nb,OUT/'Checkpoint22G_Review.ipynb')

def execute():
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    (OUT/'runtime').mkdir(exist_ok=True);os.chdir(OUT)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    nb=nbf.read(OUT/'Checkpoint22G_Review.ipynb',as_version=4);start=now()
    previous=js('notebook_execution.json') if (OUT/'notebook_execution.json').exists() else None
    try:
        NotebookClient(nb,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km).execute(env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        nbf.write(nb,OUT/'Checkpoint22G_Review.ipynb')
        result=dict(started_UTC=start,finished_UTC=now(),executed=True,transport='IPC',
          code_cells=sum(c.cell_type=='code' for c in nb.cells),errors=0,scope='review reads only;no physical jobs or model execution')
        dump('notebook_execution.json',result)
        history=js('notebook_execution_history.json') if (OUT/'notebook_execution_history.json').exists() else ([previous] if previous else [])
        history.append(result);dump('notebook_execution_history.json',history)
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
def main():
    a=argparse.ArgumentParser();a.add_argument('--execute',action='store_true');args=a.parse_args()
    if args.execute:execute()
    else:figures();reports();notebook()
if __name__=='__main__':main()
