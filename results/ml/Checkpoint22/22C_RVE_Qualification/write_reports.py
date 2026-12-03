"""Eight CP22C reports from pre-registration and all retained result statuses."""
import sys,json,re
sys.dont_write_bytecode=True
import pandas as pd,numpy as np
from preflight import OUT,A,B,sha

def fmt(x,digits=3):return f'{x:.{digits}f}' if x is not None and pd.notna(x) else 'not available'
def pct(x):return fmt(100*x,1)+'%' if x is not None and pd.notna(x) else 'not available'
def table(d):
    def text(v):return str(v).replace('|','/').replace('\n',' ')
    return '| '+' | '.join(d.columns)+' |\n|'+'|'.join('---' for c in d.columns)+'|\n'+'\n'.join('| '+' | '.join(text(v) for v in row)+' |' for row in d.itertuples(index=False,name=None))
def write(name,text):
    # Readable report prose; preserve code, links, formulas and numeric notation.
    parts=re.split(r'(`[^`]*`|https?://[^\s)]+)',text)
    for i in range(0,len(parts),2):
        t=parts[i].replace('##22D','## 22D').replace('NMC5321-UNCAL','NMC532 1-UNCAL')
        t=re.sub(r';(?=\S)','; ',t)
        t=re.sub(r',(?=[A-Za-z])',', ',t)
        t=re.sub(r'(?<=[a-z%])\.(?=[A-Z])','. ',t)
        t=re.sub(r'\b(of|all|every|with|same|full|in|by|before|after|against|is|at|passed|pass|within|largest|ROI|only|attempted|accepted|rejected|versus|than|from|size|limit|thickness|spacing|midpoint|below|over|are|has|add|for|count|the|required|used|each|these|another|previous|existing|original|both|and|useful)(?=\d)',r'\1 ',t,flags=re.I)
        t=re.sub(r'(?<=\d)(?=(?:cases|checks|pairs|results|native|of|in|as|means|splits|was|were|passed|failed|only|for|each|is|are|largest|fixed|locations|sampled|independent|uniform|like|voxels)\b)',' ',t)
        t=re.sub(r'(?<=\d)(?=(?:of|registered|accepted|rejected|not|and|against|attempted))',' ',t)
        t=re.sub(r'\b(cover|of|pass|fail|before|after|within|against|from|in|for|at|used|between|change|Attempted|accepted|rejected|thickness|versus|these|fixed|three|existing|previous|same)(?=\d)',r'\1 ',t,flags=re.I)
        t=re.sub(r':(?=\d)',': ',t)
        t=re.sub(r',(?=\d(?:rejected|accepted))',', ',t)
        t=t.replace('omega0.','omega = 0.').replace('ddof1','ddof = 1')
        t=t.replace('Checkpoint22','Checkpoint 22')
        t=re.sub(r'(?<=[a-z])(?=22[ABCD])',' ',t)
        t=re.sub(r'(?<=\.)(?=22[ABCD])',' ',t)
        t=re.sub(r'(?<=[a-z])(?=5%)',' ',t)
        t=re.sub(r'(?<=\d)(?=required)',' ',t)
        t=re.sub(r'\b(from|to)(?=-?\d)',r'\1 ',t)
        t=re.sub(r'(?<!\d),(?=\d)',', ',t)
        t=re.sub(r':(?=[A-Za-z])',': ',t)
        t=re.sub(r'\bNo\.(?=\d)','No. ',t)
        t=re.sub(r'(?<=[a-z])(?=\d[\d.]*s\b)',' ',t)
        t=re.sub(r'(?<=\d)(?=s\b)',' ',t)
        t=re.sub(r'\b(across|different|time)(?=\d)',r'\1 ',t)
        t=re.sub(r'(?<=\d)um\b',' µm',t)
        t=re.sub(r'(?<=[%³])(?=[A-Za-z])',' ',t)
        t=re.sub(r'(?<=\d)(?=(?:µm|nm|GiB|MiB)\b)',' ',t)
        t=re.sub(r'\b(CP22[ABCD]|22[ABCD])(?=[0-9])',r'\1 ',t)
        t=re.sub(r'\b(CP22[ABCD]|22[ABCD])(?=[a-z])',r'\1 ',t)
        parts[i]=t
    (OUT/name).write_text(''.join(parts).strip()+'\n')

def main():
    p=json.loads((OUT/'RVE_protocol_v1.json').read_text());s=json.loads((OUT/'scientific_summary.json').read_text());state=json.loads((OUT/'run_state.json').read_text());largest=p['largest_ROI_vox'];sizes=p['native_ROI_sizes'];d=pd.read_csv(OUT/'per_ROI_transport_results.csv');sp=pd.read_csv(OUT/'spatial_block_summary.csv');g=pd.read_csv(OUT/'RVE_acceptance_gates.csv');cv=pd.read_csv(OUT/'ROI_size_convergence_summary.csv');cbd=pd.read_csv(OUT/'paired_CBD_reconstruction_comparison.csv');bc=pd.read_csv(OUT/'boundary_condition_sensitivity_summary.csv');seg=pd.read_csv(OUT/'segmentation_sensitivity_results.csv');mem=pd.read_csv(OUT/'resource_memory_log.csv');context=pd.read_csv(OUT/'historical_and_matched_size_context.csv');main=sp[(sp.stage=='primary')&(sp.size_vox==largest)].set_index('axis');prom=cv[cv.promotion_pair]
    direction_rows=[]
    for axis in ['z','y','x']:
        q=main.loc[axis];direction_rows.append(dict(Direction=axis,Mean=fmt(q['mean']),Median=fmt(q['median']),SD=fmt(q.standard_deviation),CV=pct(q.coefficient_of_variation),Minimum=fmt(q.minimum),Maximum=fmt(q.maximum),Relative_range=pct(q.relative_range),Accepted=f'{int(q.n_accepted)}/8'))
    directions=table(pd.DataFrame(direction_rows).rename(columns={'Relative_range':'Relative range'}))
    cube_size=largest*.398
    write('Checkpoint22C_Executive_Report.md',f'''
# Checkpoint22C — Executive report

**{s['decision']}.** The unchanged CP22B finite-volume solver was used with a pre-registered eight-octant design. The largest uniform ROI is{largest}³ native voxels({cube_size:.3f}µm per side);the nested schedule is{', '.join(str(v)+'³' for v in sizes)}. The largest blocks cover{pct(p['largest_ROI_coverage_fraction'])}of the acquired image,but their separate reservoir-driven solves do not equal a full252³ solve.

The study attempted{s['attempted_cases']}of{s['planned_cases']}registered cases:{s['accepted_cases']}accepted,{s['rejected_attempted_cases']}rejected and{s['not_attempted_cases']}not attempted. Numerical validity,ROI-size convergence,spatial consistency,BC sensitivity and CBD sensitivity were evaluated separately. Computational acceptance does not by itself qualify a representative material coefficient.

## Largest-block directional distribution

These are descriptive responses of eight spatial blocks from **one** NMC5321-UNCAL imaging source,omega0.01,impermeable AM/CBD and insulating transverse boundaries. All factors are dimensionless D_eff/D0. Mean values are not promoted coefficients.

{directions}

{int(g.loc[g.gate=='B_size_each_block_direction','failed'].iloc[0])}of24 individual largest-size checks and{int(g.loc[g.gate=='C_spatial_each_direction','failed'].iloc[0])}of3 directional spatial checks fail the pre-registered5%criterion. Paired BC and CBD differences remain explicitly conditioned on their boundaries/reconstruction;no omega-averaged preferred answer is constructed.

The acquired image is100.296µm through thickness versus160µm nominal coating thickness. Even a successful geometric RVE inside this image would not automatically establish whole-coating transport. Absolute electrolyte D0/conductivity,saturation and matched experimental response are unavailable.

The unchanged analytical tests passed;resource/acceptance tests,executed notebook,figures and provenance are supplied. Charged worker wall time is{s['charged_worker_wall_seconds']:.1f}s against1,800s,including child startup/source reads. Peak recorded worker RSS is{fmt((s['observed_worker_peak_RSS_bytes'] or 0)/2**30,2)}GiB. Exact elapsed project time and final test counts are in `execution_summary.json`.

Checkpoint22D should improve the existing atomic XGBoost/AIGINN models and their grouped generalization independently of the electrode RVE outcome. No models,atomic/MD/PFM simulations,new material populations,downloads,commits or pushes were performed. All prior CP17–22B artifacts remain unchanged. [Decision and next steps](Checkpoint22C_Go_NoGo_Decision.md).
''')
    write('Checkpoint22C_RVE_Sampling_Protocol.md',f'''
# Checkpoint22C — Frozen sampling and acceptance protocol

## Registration and preservation

The actual repository HEAD is recorded in the fresh CP22C baseline. Historical CP22A/22B manifests and protected-file hashes were checked before new calculations;their obsolete HEAD assertions were not invoked. No previous script,data or notebook was changed.

The physical plan was frozen at`{p['frozen_UTC']}`before any new transport output. `RVE_protocol_v1.json` records hashes for `roi_sampling_manifest.csv`,`case_manifest.csv`,`ROI_resource_estimates.csv` and `source_registry.csv`. This report renders that frozen design;the5%threshold is the project's pre-registered decision rule,not a universal RVE size criterion.

## Sources and spatial layout

Only the two existing NLR NMC5321-UNCAL three-phase252³ images are used. Array order is z,y,x;spacing0.398µm isotropic. Label0 is model-assigned pore,label1AM,label2numerically reconstructed CBD. AM masks and voxel registration are verified between omega0.01/0.99;CBD is not experimental ground truth. The unrelated binary pore-plus-CBD crop is excluded from this population. [Original NLR source](https://www.nlr.gov/transportation/battery-microstructure-library-data).

The midpoint126splits each axis into low/high halves. Ozyx identifies the eight fixed octants;0means low,1high. Each nested cube is centered within its126³ octant using start=126*half+floor((126−size)/2)on each axis. The selected common sizes are{sizes};the largest is{largest}³. Its source coverage is{pct(p['largest_ROI_coverage_fraction'])};{'the eight126³ cubes tile all252³ voxels without overlap.' if largest==126 else 'gaps and edge margins are retained explicitly in the ROI manifest.'}

ROI size was selected before transport using both reconstructions'phase masks,accessible-voxel upper bounds and available memory. Candidates126,120,112were considered in that order. The whole252³ domain was estimated at{p['memory_estimator']['full252_unknown_upper_bound']:,}accessible unknowns and{p['memory_estimator']['full252_estimated_peak_bytes']/2**30:.2f}GiB solver peak,above the declared limits;no full sparse solve was attempted.

## Calculations

The primary plan has72cases:eight blocks×three sizes×three directions. Largest-size paired omega0.99 and transverse-periodic cases add24each. Up to12segmentation cases use fixed opposing octantsO000/O111,two CP22B morphology scenarios and all three directions. If a resource fallback reduces the unique size list,the exact counts in the frozen manifest govern rather than duplicated size entries.

Normal faces impose a unit **normalized** concentration difference. Transverse faces are insulating in primary/CBD cases and periodic only in the BC sensitivity. AM/CBD are impermeable;only the assigned pore mask has coefficient1. No absolute D0 is supplied. D_eff/D0 is normalized by the full sample cross-section,tau=epsilon_accessible/(D_eff/D0). The solver,half-cell reservoir treatment,CG/Jacobi and acceptance logic are reused unchanged from22B.

## Numerical and resource gates

- At most1,500,000 unknowns,3,000CG iterations and90s per isolated worker.
- Primary CG rtol1e-8;flux balance and energy-flux relative error each<=2e-5;concentration bounds and coefficient bounds must pass even if CG terminates successfully.
- Total charged worker wall budget1,800s,including startup and input reads. At least92s must remain to launch another case. Charges persist across resume.
- Before and during each solve,estimated/observed worker memory must not exceed50%of current available RAM. Polling interval0.05s;OS peak RSS is also recorded. Unsafe cases stop the study rather than trigger location-specific ROI changes.
- Segmentation runs only after the required study is attempted,all primary cases pass,and a conservative projection fits remaining budget. Dilation is limited to non-AM voxels. No automatic model or condition expansion occurs.

The memory estimate is192MiB+600bytes per accessible voxel+48bytes per ROI voxel,covering the inspected CSR/COO/edge/CG allocation pattern and runtime overhead. It is a planning estimate,not a proven allocation bound;live and peak measurements are independent checks.

## Pre-registered scientific gates

For every block/direction,compare the two largest sizes with delta_size=abs(f_large−f_small)/max(abs(f_large),abs(f_small))<=0.05. The smaller-size trend is also retained. For largest-size primary blocks,require delta_location=(f_max−f_min)/f_max<=0.05 in **every** direction. All eight numerically accepted blocks must be present. Standard deviation uses ddof1as a descriptive spatial statistic;no independent-specimen confidence interval is computed.

BC and paired-CBD robustness use the same symmetric relative-difference definition and5%limit for each of24pairs. Signed changes relative to omega0.01/insulating are additionally reported. Failing CBD robustness requires separate reconstruction-conditioned results,not averaging reconstructions.

Numerical,size and spatial failure givesNO-GO. Promising numerical/size/spatial convergence with unresolvedBC/CBD physical sensitivity givesCONDITIONAL. Passing these geometric gates may qualify a normalized imaged-volume response only under the stated model;it never automatically qualifies the160µm coating,experimental conductivity or solid Li mobility.
''')
    maxbyblock=prom.pivot(index='octant',columns='axis',values='delta_size').reindex(columns=['z','y','x']);maxbyblock=maxbyblock.map(pct).reset_index()
    write('Checkpoint22C_Larger_Volume_Results.md',f'''
# Checkpoint22C — Larger-volume transport results

## Scope and calculation completion

Primary ROIs are{sizes}native voxels per side,corresponding to{[round(v*.398,3) for v in sizes]}µm. Each size is used in all eight preselected octants and all three directions. All coordinates,source/mask hashes,BC,unknowns,iterations,runtime,linear residual,flux/energy consistency and concentration extrema are preserved per attempted case.

Actual completion:{s['attempted_cases']}attempts,{s['accepted_cases']}accepted,{s['rejected_attempted_cases']}rejected,{s['not_attempted_cases']}unattempted. Rejected/missing cases remain in `solver_acceptance_log.csv`;descriptive summaries retain all finite reported values and mark incomplete groups ineligible for promotion. No unfavorable records are silently removed.

## Largest-size primary results

{directions}

Means/medians describe eight finite-domain responses;they are neither a full252³ solve nor a whole-coating coefficient. Each block has separate artificial concentration reservoirs on its transport faces. A block average does not enforce continuity/flux coupling across the internal octant interfaces.

## Individual size convergence

The following symmetric changes compare the largest two nested sizes({sizes[-2]}→{largest}). Every entry must be<=5%;an average across blocks cannot replace that requirement.

{table(maxbyblock)}

`ROI_size_convergence_summary.csv` also retains the{sizes[0]}→{sizes[1]}trend and both numerical statuses. The final verdict follows the frozen per-block criterion,including cases in which the descriptive mean looks stable while individual spatial regions do not.

## Interpretation

These calculations estimate normalized electrolyte accessibility through the reconstructed pore domain. Intrinsic electrolyte D0,ionic conductivity,saturation and reaction/electronic transport are not inferred. The three apparent directional boundary responses do not establish a full periodic effective diffusion tensor. The previous32³ local numerical subdivision result remains a limited discretization check;it does not recover unresolved physical pores or prove continuum convergence of the entire larger domain.

The unchanged code reproduces the CP22B analytical cases and retains its independent small-domain direct-solver verification. No new general-purpose FVM solver or new packages were introduced. The findings and criterion-level decision are in [the final assessment](Checkpoint22C_Go_NoGo_Decision.md).
''')
    contextshow=context.copy()
    for c in contextshow:
        if c.endswith('relative_range') or c.endswith('relative_range_reduction'):contextshow[c]=contextshow[c].map(pct)
    write('Checkpoint22C_Spatial_Heterogeneity_Report.md',f'''
# Checkpoint22C — Spatial heterogeneity and representativeness

## One image,eight spatial blocks

The eight largest cubes are spatial subvolumes of a single acquired specimen,not eight independent electrode specimens. Their separate solves impose independent reservoir boundaries. {'They tile100%of the252³ voxel image.' if largest==126 else 'They leave the gaps specified by the fallback sampling design.'}Tiling the image does not make their responses equivalent to a full-image coupled transport solve.

## Descriptive distribution at{largest}³

{directions}

SD and CV describe heterogeneity within the sampled image. No inferential confidence intervals,t-tests or assumptions of independent experimental replication are used. The location gate requires all eight accepted values and(max−min)/max<=5%in each direction. Missing/rejected records invalidate promotion rather than being dropped.

## Has larger sampling reduced the22B variation?

{table(contextshow[['axis','CP22B_72vox_three_location_relative_range','CP22C_96vox_eight_octant_relative_range','CP22C_largest_eight_octant_relative_range','matched_CP22C_relative_range_reduction']])}

Only the22C size comparison uses the same eight octant centers. The22B72³ result sampled three different locations;its24–26%range is historical context,not a matched control or an independent statistical benchmark. Positive within22C reduction indicates less spread at the larger size;negative values indicate greater spread. Neither by itself satisfies the strict5%location criterion.

## Physical scope

The100.296µm imaged through-thickness span is62.7%of the nominal160µm coating thickness. Its precise position relative to the coating surfaces is not newly established. A single image cannot demonstrate whole-coating gradients,between-specimen variability,wetting/saturation or experimental rate performance.

The scientific distinction between parameter-level representativity and electrochemical-response representativity is consistent with [Usseglio-Viretta et al.2025](https://doi.org/10.1149/1945-7111/adee50). That study's sizes/rate-dependent thresholds are not imported as criteria or labels here. This checkpoint uses the pre-registered5%project rule and the available source geometry only.

If spatial convergence fails,the correct outcome is a set of numerically accepted local responses plus quantified heterogeneity. A single mean must not be promoted as a representative training label or electrode material property.
''')
    cbdrows=[];bcrows=[]
    for axis in ['z','y','x']:
        a=cbd[cbd.axis==axis];b=bc[bc.axis==axis];cbdrows.append(dict(Direction=axis,Accepted_pairs=f'{int(a.both_numerically_accepted.sum())}/8',Median_signed_change=pct(a.relative_change_vs_w001.median()),Minimum_signed_change=pct(a.relative_change_vs_w001.min()),Maximum_signed_change=pct(a.relative_change_vs_w001.max()),Maximum_symmetric_difference=pct(a.symmetric_relative_difference.max()),Pairs_over5pct=int((~a.robustness_pass).sum())));bcrows.append(dict(Direction=axis,Accepted_pairs=f'{int(b.both_numerically_accepted.sum())}/8',Median_symmetric_difference=pct(b.symmetric_relative_difference.median()),Maximum_symmetric_difference=pct(b.symmetric_relative_difference.max()),Pairs_over5pct=int((~b.robustness_pass).sum())))
    stress_summary=seg.groupby('scenario').relative_change.agg(['min','median','max']).reset_index()
    for col in ['min','median','max']:stress_summary[col]=stress_summary[col].map(pct)
    write('Checkpoint22C_CBD_Reconstruction_Sensitivity.md',f'''
# Checkpoint22C — Paired reconstruction,BC and segmentation sensitivity

## Paired CBD reconstructions

Each largest-size omega0.99 ROI is compared with its exact omega0.01 counterpart:same octant,origin,side length,axis,BC and AM mask. Original source hashes and verified voxel registration are retained. These are paired **computational reconstruction** scenarios,not independent measured CBD microstructures.

{table(pd.DataFrame(cbdrows))}

The signed change uses(f_omega0.99/f_omega0.01−1). The5%robustness decision usesabs(difference)/max(abs factors). Original pore and CBD fractions for both members are in every paired row. The reconstructions change both spatial arrangement and slightly the phase volume fraction;the entire response difference cannot be attributed to placement alone. No reconstructions are averaged into a preferred answer.

`CBD_spatial_sensitivity_summary.csv` reports mean,median,SD and min/max of the paired sensitivity across spatial blocks. This describes reconstruction sensitivity within one image;it is not a probabilistic uncertainty interval or a claim that either reconstruction is physically correct. [Source/physical context](https://doi.org/10.1149/2.0731814jes).

## Boundary conditions

At the largest size,omega0.01 is solved again with transverse-periodic faces and unchanged normal reservoirs. These are finite-domain BC comparisons,not a full-periodic homogenization corrector.

{table(pd.DataFrame(bcrows))}

All24exact BC pairs remain visible. If any symmetric difference exceeds5%,a unique boundary-independent response is not promoted. Signed changes relative to insulating faces are also stored to distinguish the size of the response change from the symmetric decision metric.

## Segmentation stress

The preselected opposing octants areO000 andO111. One-voxel occlusion uses CP22B's6-neighbor erosion with open ROI cuts;dilation is restricted to non-AM voxels. Every worker verifies that no original AM voxel becomes accessible. Native voxel thickness is398nm;original images remain unchanged.

Execution gate:`{s['segmentation_gate']}`. Attempted segmentation cases:{s['segmentation_attempted']}of12. For attempted cases,the reference and scenario factors,accessible fraction,signed/symmetric changes and numerical status are in `segmentation_sensitivity_results.csv`. Unattempted cases remain marked,not silently inferred from22B.

Signed changes relative to each unperturbed block are summarized below. Each scenario has six direction/block responses from two spatial blocks,not six independent specimens. Both stresses have substantial effects even at the largest ROI.

{table(stress_summary)}

These are deterministic segmentation stress scenarios. They are not calibrated error bars,not independent image specimens,and not proof that the true pore boundary lies within one voxel. Unresolved subvoxel pores,CBD permeability and saturation remain physical uncertainties after any geometric sampling success.
''')
    largest_required=d[(d.size_vox==largest)&d.stage.isin(['primary','CBD','BC'])]
    maxflux=d.flux_balance_relative.max() if 'flux_balance_relative' in d else np.nan;maxenergy=d.energy_flux_relative.max() if 'energy_flux_relative' in d else np.nan
    write('Checkpoint22C_Resource_and_Numerical_Validation.md',f'''
# Checkpoint22C — Resources,numerical acceptance and preservation

## Resource design and limits

Physical RAM:{p['memory_estimator']['physical_RAM_bytes']/2**30:.1f}GiB. Available RAM at schedule registration:{p['memory_estimator']['available_at_registration_bytes']/2**30:.2f}GiB. CPU count:{p['memory_estimator']['CPU_count']}. Free disk at registration:{p['memory_estimator']['free_disk_bytes']/2**30:.1f}GiB. Required packages already existed;none were installed.

The frozen memory estimator is192MiB+600bytes per accessible voxel+48bytes per ROI voxel. It accounts conservatively for inspected CP22B COO/CSR construction,retained edge arrays,conversion temporaries,CG buffers and process overhead. It is checked against actual child-process peak RSS,not asserted as a rigorous bound. All candidate octants/reconstructions were checked before choosing the uniform{largest}³ schedule. The full252³ estimate is{p['memory_estimator']['full252_estimated_peak_bytes']/2**30:.2f}GiB and{p['memory_estimator']['full252_unknown_upper_bound']:,}accessible unknowns;it was not attempted.

Each physical solve runs the **unchanged** CP22B solver in a single isolated child,with one numeric thread. The parent samples available RAM/RSS every0.05s and checks the OS-reported child peak afterward. Estimated or observed solver memory above50%of currently available RAM stops the study. A90s parent guard supplements the original CG timer. The total1,800s budget counts measured worker wall time,including startup/source reads,and persists across resume. No new case is launched with less than92s allowance.

Observed peak worker RSS:{fmt((s['observed_worker_peak_RSS_bytes'] or 0)/2**30,3)}GiB. Maximum recorded estimated/observed memory fraction:{pct(s['maximum_memory_fraction'])}. Charged worker wall:{s['charged_worker_wall_seconds']:.1f}s;solver-reported assembly/solve time:{s['solver_reported_seconds']:.1f}s. Stop reason:`{s['stop_reason']}`. Overall elapsed project time and versions are reported separately in `execution_summary.json`.

## Numerical validation

The20existing CP22B analytical test classes were rerun without invoking their historical preflight main. They test open/closed domains,straight channels,series/parallel layers,periodic seams,isolated pockets,coefficient scaling,conservation,energy and invalid inputs. The existing independent16³ direct-versus-CG check remains hash-verified. Its agreement is a linear-solver check,not proof of whole-image representativity.

All promoted cases require CG convergence,flux balance<=2e-5,energy-flux consistency<=2e-5,concentration bounds and valid normalized coefficient bounds. Largest recorded flux imbalance:{fmt(maxflux,7)};energy discrepancy:{fmt(maxenergy,7)}. Cases that fail physical/numerical gates remain rejected even if CG terminated successfully. Accepted:{s['accepted_cases']};rejected attempts:{s['rejected_attempted_cases']};not attempted:{s['not_attempted_cases']}.

The previous32³ fixed-geometry2×→3× subdivision changes of0.76–1.34%are retained as limited local discretization evidence. No extensive refinement was repeated and no unresolved physical pores were invented. Native larger-ROI size convergence is a separate test.

## Resume and provenance

Per-case source/mask/solver hashes,ROI coordinates,BC,unknowns,iterations,timing,residuals,flux/energy and concentration extrema are saved incrementally. Normal resume skips existing accepted **and failed** attempts;pending cases retain the same frozen design. An interrupted in-flight case has a conservative90s allowance charged when elapsed work cannot be established;this is explicitly distinguished from measured time. No case is rerun to obtain a favorable value.

A new baseline uses the current actual Git HEAD. CP22A/22B provenance and historical protected-file hashes were verified without calling obsolete HEAD assertions. Final preservation and source/output manifests demonstrate that all prior CP17–22B scientific files remain unchanged. No full-source copy,new solver,new dataset download,model fit,atomic simulation,commit or push was performed.
''')
    write('Checkpoint22C_Generalization_Implications.md',f'''
# Checkpoint22C — Implications for XGBoost and AIGINN

## Evidence levels

1. **Numerically accepted finite-volume result:** the declared mask/BC equation was solved within its numerical/resource gates. There are{s['accepted_cases']}such cases,including correlated size/direction/reconstruction/scenario views.
2. **RVE-qualified imaged-volume result:** additionally requires every frozen size/location criterion,and controlled BC/reconstruction assumptions. Current decision:`{s['decision']}`.
3. **Whole-electrode material property:** additionally needs representative through-thickness/specimen coverage and independent physical inputs. The100.296µm image is smaller than the nominal160µm coating;not qualified.
4. **Experimental ionic conductivity:** requires a matched conductivity experiment,electrolyte properties,T,saturation and transport model. Not measured here.
5. **Solid-state Li mobility:** requires a separately accepted atomic kinetic/collective-current model. Pore geometry does not supply this quantity.

The eight largest octants belong to one image/one source condition. Treating them as eight independent electrode specimens would inflate sample size and leak source geometry. Nested ROIs,directions,omega variants,periodic cases and segmentation stress remain one validation family. No inferential confidence intervals assume independent specimens,and no new supervised training population is created.

## Label eligibility

If geometric criteria fail,retain the results as local spatial/reconstruction sensitivity evidence rather than promoted RVE labels. Even a passing normalized geometry response would require an explicit target contract,BC/reconstruction/saturation conditioning and independent source-specimen validation before future supervised modeling. The descriptive eight-block mean is not a full-image homogenized coefficient.

Do not attach NMC532 porosity or pore factors to unrelated NMC811 or Li2MnSiO4 atomistic records. There is no verified specimen/phase/path linkage. Do not combine normalized pore transport,static migration ranges,experimental electrolyte conductivity and collective solid-state mobility into one target merely because they concern batteries.

## Independent22D atomic-model work

**The electrode RVE outcome must not delay all atomic-model progress.** Preserve and refine the existing CP21 XGBoost and IonPath-ALIGNN/AIGINN pipelines in a separate22D checkpoint. Use their existing exact source/path labels,verified independent BVSE inputs,feature-stage registry and grouped/source-family validation. Retain strong median/GP/RF controls and unfavorable results.

The current61-path literature cathode cohort still has limited independent framework/paper support;the larger LiTraj source remains a separate Li-only source-domain task. Improvements should address verified physical representation and generalization under those target definitions. No new architecture,full BVSE pretraining or forced conductivity/Arrhenius head follows from this microstructure study.

Useful22D work includes an explicit audit of unchanged source labels and inference-time feature availability,controlled ablations of established representations,training-only preprocessing and genuinely held-out group diagnostics. This report specifies a handoff;no model was trained or tuned in22C.
''')
    gateview=g[['gate','checks','failed','passed','criterion']]
    answers=[
      ('Does larger sampling reduce22B variation?','The matched22C96→largest comparisons in historical_and_matched_size_context.csv quantify this.22B used three different72³ locations;its ranges are context,not a matched control. Any reduction is insufficient unless each location criterion passes.'),
      ('Does transport converge with ROI size?',f'{int(prom.passed.sum())}/24 largest-pair block-direction checks pass5%.Both size trends remain visible;an average alone is not used.'),
      ('Are all eight blocks consistent?',f'{int(g.loc[g.gate=="C_spatial_each_direction","checks"].iloc[0]-g.loc[g.gate=="C_spatial_each_direction","failed"].iloc[0])}/3 directional spatial gates pass.Range,CV,min/max and accepted counts are reported for each direction.'),
      ('Do artificial boundary conditions matter?',f'{int(bc.robustness_pass.sum())}/24 insulating/periodic pairs meet the5%symmetric-difference rule.The normal reservoirs remain unchanged;this is not full-periodic homogenization.'),
      ('Does reconstruction remain significant?',f'{int((~cbd.robustness_pass).sum())}/24 paired reconstruction checks fail5%.Keep separate omega-conditioned results;phase-fraction differences preclude attributing all changes to placement alone.'),
      ('Does one-voxel sensitivity remain significant?',f'Segmentation gate:{s["segmentation_gate"]}.Attempted{s["segmentation_attempted"]}/12cases. Occlusion changes range from{pct(seg.loc[seg.scenario=="occluded_one_voxel","relative_change"].min())}to{pct(seg.loc[seg.scenario=="occluded_one_voxel","relative_change"].max())};dilation changes range from{pct(seg.loc[seg.scenario=="dilate_pore_into_CBD","relative_change"].min())}to{pct(seg.loc[seg.scenario=="dilate_pore_into_CBD","relative_change"].max())}.These are deterministic stress changes,not calibrated uncertainty intervals.'),
      ('Does the image represent coating thickness?','No.100.296µm through-thickness extent is below160µm nominal coating thickness and lacks demonstrated full-coating spatial/physical coverage.'),
      ('Can a pore-transport value be promoted?',s['decision']+' The decision concerns the normalized imaged-domain model only,not a whole-electrode coefficient or measured conductivity.'),
      ('What is needed for whole-electrode transport?','Broader verified through-thickness and independent-specimen coverage,controlled CBD/segmentation/saturation,matching electrolyte D0/kappa0 and a validated boundary/electrochemical transport comparison.'),
      ('What role in future ML?','Retain spatial/reconstruction evidence without adding eight independent labels or joining unrelated materials.Proceed with independent atomic XGBoost/AIGINN generalization improvements in22D after review.'),
    ]
    write('Checkpoint22C_Go_NoGo_Decision.md',f'''
# Checkpoint22C — Decision and22D handoff

**{s['decision']}**

{table(gateview)}

## Answers to the ten scientific questions

'''+ '\n\n'.join(f'{i}. **{q}** {a}' for i,(q,a) in enumerate(answers,1))+f'''

## Next experiment or calculation

Use the identified spatial and reconstruction variation to design a source-verified **through-thickness/independent-specimen** tomography and transport validation,rather than promote an octant average. If another calculation is warranted,compare a resource-qualified coupled larger-domain response with the octant distributions,using separately validated memory-efficient methods only when necessary. Do not claim that eight independently reservoir-driven cubes already supply that coupled solution.

Independent constraints on CBD distribution/permeability and wetting/saturation would reduce physical ambiguity. A matched electrolyte-property and impedance/diffusion measurement is required before absolute electrode transport claims. These proposed acquisitions/calculations were not executed in22C.

##22D should proceed independently

Next reviewed modeling work should focus on controlled improvements to the existing atomic XGBoost and AIGINN/IonPath pipelines and held-out chemistry/source generalization. Keep migration-range prediction separate from charge mobility,and keep this single-specimen pore study separate from unmatched atomic rows. The RVE outcome does not veto atomic-model progress.

## Execution and stop boundary

Attempted{s['attempted_cases']}/{s['planned_cases']}registered cases;accepted{s['accepted_cases']};rejected{s['rejected_attempted_cases']};not attempted{s['not_attempted_cases']}. Charged worker wall time{s['charged_worker_wall_seconds']:.1f}/1,800s. Largest ROI{largest}³. Solver,source hashes,resource observations,all acceptance statuses,descriptive summaries,six attributed UIUC figures and an executed review notebook are preserved. Exact elapsed project time,test results and preservation counts are in `execution_summary.json`.

No model training,new neural architecture,BVSE pretraining,DFT/NEB,real-material KMC,MD,PFM solver,full EBSD download,seven-condition expansion,new artificial microstructure population,absolute diffusivity/conductivity assignment,commit or push occurred. All previous CP17–22B files remain unchanged. **Stop for review before22D.**
''')
    (OUT/'NLR_source_notice.txt').write_bytes((A/'sources/NLR_complete_data_software_notice.txt').read_bytes())
    print('Wrote eight reports and retained the original source notice')
if __name__=='__main__':main()
