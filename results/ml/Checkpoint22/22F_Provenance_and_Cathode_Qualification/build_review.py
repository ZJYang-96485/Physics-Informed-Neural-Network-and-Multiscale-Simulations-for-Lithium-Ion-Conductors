"""Build the eight requested reports, two UIUC figures and an executed review.

Notebook execution reads qualified tables; it does not call retrieval/generation,
model, NEB, phonon or transport runners. --execute uses an isolated IPC kernel.
"""
import os,sys,json,argparse,re
from pathlib import Path
from datetime import datetime,timezone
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
import nbformat as nbf
from preservation import ROOT,E,dump
NAVY='#13294B';ORANGE='#E84A27';GREY='#707372'

def read(name):return pd.read_csv(OUT/name)
def js(name):return json.loads((OUT/name).read_text())
def table(d):return d.to_markdown(index=False)
def polish(text):
    """Readable prose without altering URLs,identifiers or mathematical notation."""
    protected=r'(`[^`]*`|https?://[^\s)>]+|\]\([^)]+\)|\\\[.*?\\\]|\\\(.*?\\\)|\$\$.*?\$\$|\$[^$]*\$)'
    parts=re.split(protected,text,flags=re.S)
    for i in range(0,len(parts),2):
        s=parts[i]
        s=re.sub(r'([,;:])(?=[A-Za-z])',r'\1 ',s)
        words='a|all|apply|at|coherent|for|independent|path|the|across|among|angle|around|common|covers|electronic|energy|exchange|existing|force|forward|fraction|identifies|indices|is|ltol|not|old|other|page|permit|plus|records|remains|residual|reverse|saddle|smearing|stable|stol|strain|targets?|then|through|travels|versus|from|of|over|requires?|costs?|gives?|sizes?|maximum|about|and|after|before|each|only|with|has|steps|reproduces?|first|three|two|one|table'
        s=re.sub(r'\b('+words+r')(?=\d)',r'\1 ',s,flags=re.I)
        s=re.sub(r',(?=\d)',', ',s)
        s=s.replace("CP22E's17", "CP22E's 17").replace('CP22E93','CP22E 93')
        s=s.replace('FP0.002','FP 0.002').replace('Publisher403','Publisher 403')
        s=s.replace('**Resource basis:**127','**Resource basis:** 127').replace('follow-ups:**4819','follow-ups:** 4819')
        s=re.sub(r'(?<=\d)(?=[a-z]{3,}\b)',' ',s)
        s=re.sub(r'(?<=\d)(?=(?:ICSD|LiTraj|KiB|Li\b|Å)\b)',' ',s)
        s=s.replace('al.2015','al. 2015').replace('al.2018','al. 2018').replace('al.2022','al. 2022')
        s=s.replace('VASP/PAW/PBE,520','VASP/PAW/PBE, 520').replace('Pmn21,not','Pmn21, not')
        parts[i]=s
    return ''.join(parts)
def report(name,title,body):
    (OUT/f'Checkpoint22F_{name}.md').write_text(f'# Checkpoint 22F — {title}\n\n'+polish(body.strip())+'\n')
def save(fig,name,caption):
    (OUT/'figures').mkdir(exist_ok=True)
    for ext in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{ext}',dpi=300,facecolor='white',bbox_inches='tight')
    plt.close(fig);(OUT/'figures'/f'{name}_caption.md').write_text(polish(caption)+'\n')

def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
      'axes.spines.right':False,'axes.labelcolor':NAVY,'text.color':NAVY,'axes.titlecolor':NAVY,'svg.fonttype':'none'})
    fig,axes=plt.subplots(1,2,figsize=(10,4.1),layout='constrained',gridspec_kw={'width_ratios':[1.25,1]})
    labels=['Exported endpoints + images','Source-only scalar features','Source-derived unique MIC',
            'Original parent + edge input','Record-linked convergence','Fully recovered provenance']
    values=[93,93,93,0,0,0];pos=np.arange(6)
    axes[0].barh(pos,values,color=[NAVY]*3+[ORANGE]*3,height=.6)
    axes[0].set_yticks(pos,labels);axes[0].invert_yaxis();axes[0].set(xlim=(0,108),xlabel='Paths in the 93-record recovery shortlist',title='A   Evidence availability')
    for i,v in enumerate(values):axes[0].text(v+2,i,str(v),va='center',fontweight='bold')
    axes[0].grid(axis='x',alpha=.15);axes[0].set_axisbelow(True)
    labs=['Approximate relationship','Unresolved','Exact parent/path certified']
    vals=[10,1,0];axes[1].barh(np.arange(3),vals,color=[NAVY,GREY,ORANGE],height=.5)
    axes[1].set_yticks(range(3),labs);axes[1].invert_yaxis();axes[1].set(xlim=(0,12),xticks=[0,2,4,6,8,10],xlabel='Flagged FP-DeErr paths (n = 11)',title='B   Overlap adjudication')
    for i,v in enumerate(vals):axes[1].text(v+.2,i,str(v),va='center',fontweight='bold')
    axes[1].text(.02,-.28,'All 11 remain conservatively excluded.',transform=axes[1].transAxes,fontsize=9,color=ORANGE)
    save(fig,'CP22F_01_evidence_and_overlap',
      'Independent availability checks for the93 recovery candidates (A), and path-level adjudication of11 flagged overlaps (B). Counts are not an exclusion waterfall. Source-derived unique minimum-image vectors are available, while original parent/DFT edge-choice certificates and record-linked convergence histories remain unrecovered. Approximate relationships do not clear independence. Inputs: metadata_recovery_matrix_93.csv and parent_overlap_adjudication.csv; no model inference.')
    fig,ax=plt.subplots(figsize=(8.6,3.5),layout='constrained')
    names=['One full Hessian','IS + saddle','IS + FS + saddle'];counts=[1524,3048,4572]
    ax.barh(range(3),counts,height=.55,color=[NAVY,NAVY,ORANGE]);ax.set_yticks(range(3),names);ax.invert_yaxis()
    for i,v in enumerate(counts):ax.text(v+75,i,f'{v:,}',va='center',fontweight='bold')
    ax.set(xlim=(0,5350),xlabel='Unreduced displaced-force evaluations (two displacement sizes)',title='127-atom pilot: full Hessian resource scope')
    ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
    ax.text(.01,-.31,'No endpoint-spectrum reuse approved. Hardware time is unknown.\nCounts exclude relaxations, NEB iterations, reference forces and failed SCF steps.',
            transform=ax.transAxes,fontsize=9,color=GREY)
    save(fig,'CP22F_02_pilot_resource_scope',
      'Conditional arithmetic, not executed calculations or a hardware-time forecast. A127-atom full Cartesian Hessian uses2×3×127=762 central displaced-force evaluations per step size; two sizes use1524 per state. A defensible two-direction harmonic reference needs the initial state(IS),final state(FS) and a common saddle unless endpoint-spectrum equivalence is independently justified. No such reuse is approved. Reuses CP18 finite-displacement plan and explicit CP22F accounting;0 force jobs executed.')

def reports():
    p=js('provenance_recovery_summary.json');o=js('overlap_summary.json');c=js('cathode_qualification_summary.json')
    m=js('pilot_readiness_summary.json');families=read('family_literature_registry.csv');overlap=read('parent_overlap_adjudication.csv')
    scope=js('source_scope_summary.json');http=js('http_retrieval_receipts.json')
    attempts=len(http);success=sum(x['status'] in ['retrieved','cached'] for x in http)
    summary=pd.DataFrame([
      ['Recovery candidates / fully / partially recovered','93 / 0 / 93'],
      ['Original per-run protocol/convergence bundles recovered','0'],
      ['Flagged overlaps: approximate / unresolved / identity-cleared','10 / 1 / 0'],
      ['Strict external Li / current conditional admissions / exact BVSE pairs','0 / 0 / 0'],
      ['Source-matched verified cathode phases / paths','0 / 0'],
      ['Archived pilot references verified / accepted physical rates','2 / 0']],columns=['Question','Result'])
    report('Executive_Report','Provenance recovery and pilot qualification',f'''
**Evidence improved, but external evaluation and the first physical NEB remain NO-GO.** The main recovery is authoritative source-wide metadata and its scope, not original per-run calculation logs. No model was trained, refit or queried; no physical simulation, author contact, commit or push occurred.

{table(summary)}

The [current official repository](https://github.com/mogroupumd/FP-DeErr/tree/727fcac9ab621e475f9da7b23738608b12770447/Ion_migration_NEB) still contains the exact cached reference blob. Its documentation distinguishes the original DFT references from the separate static-on-FP generator. The [Figshare deposit](https://doi.org/10.6084/m9.figshare.33332610.v2) supplies manuscript-derived DFT settings and the authors' material-count definition. We recovered only a16 KiB compressed metadata prefix of its differently hashed gzip, without copying the archive or importing its structures/targets.

The documented matcher reproduces **106 groups from109 ICSD entries** on each of four endpoint variants. Nine paths across five ICSDs omit nominal minor species, matching the documented species-absence rule. CP22E's17 fractional-composition discrepancies use a different definition; both are preserved. These results remove apparent scope conflicts without inventing new materials or relabeling paths. See [reproduction](documented_material_count_reproduction.csv) and [species reconciliation](nominal_species_scope_reconciliation.csv).

Fifteen full-species parent comparisons give10 approximate path-level relationships and1 unresolved path. **All11 remain excluded**; no exact parent or exact path was certified. A future conservative whole-group exclusion plan identifies8 LiTraj groups/30 paths but is not executed. The other93 are not automatically certified independent.

The eight literature leads remain family-level evidence. The recovered [LiVOPO4 manuscript](https://www.osti.gov/servlets/purl/1265668) supports synthesis and reversible cathode cycling for reported alpha-I material, but cannot certify the ordered FP source phase/path. **4819|17,247216|199 and99619|1 are the most direct rechargeable-cathode family follow-ups**, not admitted cathode records. Li6VCl8 is a primary thermal cathode; LLZO is an electrolyte; Li2VSiO5 is primarily an anode lead; LiTiPO5 belongs to a doped-conductor screening context.

The Pmn21 Li2MnSiO4/mp-559240 package reuses the existing14-step queue and narrows the first reference to nine dependent stages. First qualify the32-atom electronic/magnetic protocol and independently stable127-atom vacancy endpoints. The old five-image path is an initializer. Without approved endpoint-spectrum reuse, IS+FS+saddle full Hessians at two displacement sizes require **4572 displaced-force evaluations**, versus3048 for IS+saddle alone; hardware hours are unknown.

Retrieval accounting: **{attempts} scripted HTTP attempts**, **{success} retained successful responses**, including one permitted retry of ten initial sandbox DNS failures; six pinned GitHub files plus repository inventory and one bounded gzip-prefix request are separately recorded. Publisher403/404s and COD timeouts are access failures, not proof of universal unavailability. No broad new search across101 unresolved identifiers was repeated. See [retrieval receipts](http_retrieval_receipts.json), [source manifest](source_provenance_manifest.csv), and [final execution record](execution_summary.json) for actual elapsed time and complete scope.

All changes are confined to CP22F. The [executed review notebook](Checkpoint22F_Review.ipynb) documents methods, new evidence, incomplete gates, figures and decisions. Previous notebooks/checkpoints remain unchanged. Stop for review before a new checkpoint.
''')
    report('93_Path_Provenance_Recovery','93-path record-level recovery',f'''
**0 fully recovered;93 partially recovered; all93 need author clarification.** Primary recovery classes are mutually exclusive; the author-request flag is separate. None is labeled universally publicly unavailable or conflicting merely because access failed. The [matrix](metadata_recovery_matrix_93.csv) has exactly the CP22E93 IDs; the [long evidence registry](record_provenance_evidence_registry.csv) records30 evidence fields per path with URLs, file hashes, timestamps, JSON pointers, scope and paraphrased excerpts. No source barriers were edited.

Each record retains source-only start/end structures, original private source-file hashes/row pointer, actual mover index, ordered species, seven exported DFT structures/energies/Cartesian forces and explicit direct endpoint correspondence. The93 source MIC vectors are unique and independently computable. Post-target winding diagnostics agree after endpoint relaxation correction, but **are not archived original DFT edge-choice inputs**. Original pristine parent, edge/path-choice certificate and iterative endpoint histories remain missing. A discrete highest-energy image is not a converged saddle.

Newly recovered [deposit root metadata](sources/Figshare_v2_recovered_root_metadata.json) explicitly identifies itself as compiled from the manuscript Methods. It documents VASP/PAW/PBE,520 eV, spin polarization, MP-style Dudarev U where applicable, Gaussian smearing0.05 eV, fixed-cell endpoint relaxation (electronic1e-6 eV, ionic-energy1e-4 eV, maximum1000 steps), and seven-image NEB (force0.05 eV/Å, maximum1000 steps). These are **source-wide**, not93 verified input decks. The endpoint ionic-energy threshold is not a force threshold, and the FP0.002 eV/Å endpoint setting is not a DFT setting. Numerical U assignments, MAGMOM, actual spin states, KPOINTS, PAW versions/hashes and individual convergence outcomes are unrecovered. The [protocol table](sourcewide_protocol_recovery.csv) keeps that distinction explicit.

The official tree, data README, ignore rules, two generation notebooks and analysis code were inspected without execution. No original run directories/INCAR/KPOINTS/OUTCAR/vasprun histories were located in that tree. The published DFT-static-on-FP generator has a different purpose; its NSW/IBRION/default inputs cannot substitute for original reference-run metadata. The arXiv source endpoint returned a PDF rather than the expected archive and no supplement inventory was recovered from it. This is an unsuccessful targeted request, not a proof that no supporting files exist elsewhere.

The cached repository gzip SHA256 remains `e211dc4a88fe5739218d6b1e47404624225c5a0d787f4dcce3ef61a5574087c4`; its Git blob matches the pinned current tree. The current deposit has a different metadata wrapper/hash. The metadata prefix's common154 path keys agree; equality of its full coordinates/energies is **not independently verified**. No second reference archive was downloaded. Exact receipts and the bounded range are in [deposit_header_retrieval.json](deposit_header_retrieval.json).

Original per-image Cartesian forces permit diagnostic norms; they do not establish NEB-projected perpendicular/climbing residuals or electronic/optimizer convergence. No maximum-iteration termination is interpreted as success. [Author_Request_Draft.md](Author_Request_Draft.md) requests the exact missing original records, PAW identities rather than licensed payload, and path/parent clarification. It remains unsent.

The material-count and nominal-species issues are now reconciled reproducibly:106 groups on all four variants,9 species-absence paths/five IDs, versus17 separate normalized-fraction differences. This resolves definitions, not per-run protocol, synthesis, or independence gates.
''')
    report('Parent_Overlap_Adjudication','Parent/path overlap adjudication',f'''
**No flagged record is cleared for independent external testing.** All11 IDs were evaluated through15 FP/LiTraj comparisons. Ten have approximate full-species structural relationships;38167|2 remains unresolved. No exact parent/path identity was certified, and no pair was merged.

{table(overlap[[x for x in ['FPDeErr_record_id','relationship','conservative_external_exclusion'] if x in overlap]])}

The [pair table](parent_overlap_pair_adjudication.csv) preserves raw coordinate fingerprints, actual source mover index, full species, supercell transforms, site permutations, translations, affine site residuals, principal cell strains and candidate edge hypotheses. Endpoint union adds the actual mobile-ion species at its final site; it is a **screening construction, not a certified original pristine parent**. No charge/vacancy equivalence is inferred.

Species-preserving StructureMatcher uses no volume scaling, no primitive reduction and explicit supercell matching at the earlier blocking tolerances(ltol0.05,stol0.05,angle2°), then a prototype diagnostic(0.2,0.3,5°). The stored integer transform handles supercell correspondence; a primitive conventional-basis claim is not manufactured. A certified periodic-image search supplies triclinic distances; a proper Procrustes rotation distinguishes rigid lattice alignment from strain. Exact numerical identity gates are maximum site residual1e-4 Å and maximum principal strain1e-5 with proper rotation. These are declared audit gates, not a universal polymorph criterion.

For approximate matches, native parent indices and integer-image closure are recorded. [Approximate edge hypotheses](approximate_edge_hypotheses.csv) remain hypotheses: neither comparable endpoints nor a matching native index pair certifies the same vacancy cell, electronic state or migration route. The unique-source-MIC gate also fails for247216|199, so no path hypothesis is certified there.

The [conservative exclusion plan](conservative_parent_group_exclusion_plan.csv) covers8 complete LiTraj structure-equivalence groups/30 paths, including aliases beyond the directly named material. This plan is **not a purge or refit**. All11 FP paths remain blocked under current frozen models. Remaining FP records retain unverified independence; absence of a flagged approximate hit is not proof of no overlap.
''')
    report('Cathode_Phase_Qualification','Cathode phase and role evidence',f'''
**0 exact source-matched cathode phases and0 verified cathode paths.** Eight prioritized ICSD leads correspond to seven original family papers and nine FP paths. The [family registry](family_literature_registry.csv) and [path crosswalk](exact_crystallographic_phase_crosswalk.csv) separate role evidence from exact crystallographic, defect and SOC correspondence. The [verified subset](verified_cathode_subset.csv) is deliberately empty with its schema preserved. CP22E classifications remain unchanged; this is an additional evidence layer.

{table(families[['icsd_id','formula_lead','family_role_classification','primary_DOI']])}

**Rechargeable cathode follow-ups:**4819|17 and247216|199 are distinct lithium copper pyroborate source structures, linked to the [Strauss electrode study](https://doi.org/10.1039/C6CP01581F). The recovered HAL catalog confirms its title/DOI but provides no manuscript-file URL. Primary/SI access and exact crystallographic lookups failed; no coordinates were guessed from the formula. Its high-temperature ionic conductivity is not an ambient electrode-conductivity label. Source SOC and vacancy occupancy remain unresolved.

For99619|1, the recovered [He et al.2015 manuscript](https://www.osti.gov/servlets/purl/1265668) directly documents alpha-I LiVOPO4 synthesis and room-temperature reversible Li-metal half-cell cycling. PDF page3/Table1 gives parent P4/nmm and lattice metrics, visually checked against the rendered table. It does not provide the complete ordered parent coordinates needed for the source linkage. Table2 is chemically lithiated Li2VOPO4, with different composition/occupancies: substituting it would create a false match. FP endpoint-union Aem2 may reflect ordering or the union construction; neither space-group naming nor metric resemblance alone settles the phase.

For100834|1, [Giagloglou et al.2018](https://doi.org/10.1149/2.1231814jes) reports Li6VCl8 sealed-tube synthesis and primary thermal discharge. Fm-3m/a=10.294 Å matches the nominal source metric, but full ordered-coordinate/ICSD correspondence is missing and the discharge is conversion at500°C, not rechargeable ambient intercalation evidence.

For19991|1, the [garnet primary paper](https://doi.org/10.1002/anie.200701144) supports a solid-electrolyte family, not cathode function; its cubic description does not establish correspondence to the source's ordered tetragonal diagnostic. For39761|14, [Jun et al.2022](https://doi.org/10.1038/s41563-022-01222-4) is computational conductor-framework evidence with modified compositions, not cathode cycling of the exact source phase. The cached filename includes He2022 for historical retrieval naming; the actual paper authors/DOI were checked from its first page.

For417280|2 and|13, the [2023 anode paper](https://doi.org/10.1021/acs.chemmater.3c00395) and [2025 anode primary abstract](https://doi.org/10.1016/j.cej.2025.167184) motivate anode research. A separately reported symmetric-cell positive-electrode use remains a context-dependent follow-up, not evidence that the exact FP phase is a qualified rechargeable cathode. Its CIF/order/SOC are unresolved. For49564|17, the [1984 Chevrel neutron study](https://doi.org/10.1016/0022-4596(84)90146-4) resolves disordered Li sites in Li3.3Mo6S8; it does not identify the source's ordered vacancy realization. Related low-x electrochemistry is not a matching high-x cathode specimen.

No repeat broad search over101 remaining unresolved IDs was undertaken. Highest-value acquisition is accessible original CIF/ICSD publication linkage and ordered-defect correspondence for the three direct rechargeable-family follow-ups, alongside the original FP run bundle. No incidental search result entered the verified subset.
''')
    report('Conditional_External_Test_Assessment','Two future external-test routes','''
**A conditional stress test is defensible in principle, but no records are admitted for execution now.** [CP22F_conditional_v1](conditional_external_test_admission_specification.json) is frozen before any predictions. It does not weaken or overwrite CP22E's strict policy.

| Requirement | Strict external validation | Conditional cross-protocol stress test |
|---|---|---|
| Exact path/edge and legitimate pre-target inputs | Mandatory | Mandatory |
| Parent/path leakage protection | Mandatory | Mandatory;all11 flagged paths excluded |
| Original reference quality and run provenance | Sufficient evidence required | Some missing input/history metadata may be tolerated with explicit limitations |
| Methodology meaning | Independent DFT reference under declared strict gates | Published-source,cross-protocol DFT stress |
| Experimental/cathode-design claim | Not supplied by DFT alone | Prohibited |
| Current admitted Li records | 0 | 0 |

The supplied source endpoints permit104 Li scalar-feature rows,93 after limited orientation/flag screening. Their MIC and target-winding compatibility establish a useful numerical correspondence. They do not yet independently certify original parent/path choice or rule out training equivalence across all populations. A reviewer must explicitly close these mandatory gates record by record before executing the conditional route. An original NEB input or author-certified mapping is the cleanest way to resolve alternate route/periodic-image ambiguity. No state may be inferred from target images to make a predictor appear pre-target.

Conditional evaluation may tolerate absent KPOINTS, numerical U, PAW identity, MAGMOM or convergence histories only after its exact-path, input and independence gates pass. It must retain those omissions as uncertainty, report source-method differences, and use the label **published-source,cross-protocol DFT stress test**. It is neither strict external validation nor experimental validation, same-protocol accuracy, or cathode-design qualification.

Target remains sampled profile range max(E)-min(E), with separately reported forward/reverse endpoint barriers and retained internal-minimum cases. This is not conductivity/diffusivity or a proven physical saddle height. Freeze inclusion IDs and model state hashes before any evaluation; report group-balanced and pooled results, training-domain coverage and all reasons for exclusion. No external-label-based tuning or error-based deletions are permitted. Stored GP/RF inference states are currently absent, and this checkpoint does not authorize a refit. XGBoost/AIGINN states remain untouched. Exact paired BVSE population remains0; no formula-level join is allowed.
''')
    report('Li2MnSiO4_Pilot_Readiness','First Li2MnSiO4 reference specification',r'''
**Pmn21 Li2MnSiO4/mp-559240 remains the selected minimum reference; first directional NEB is not ready.** The [nine-stage manifest](Li2MnSiO4_first_pilot_calculation_manifest.csv) maps to the existing14-step CP22E queue. Inputs are referenced by exact path/hash in the [input manifest](pilot_input_manifest.csv), without duplicating source structures or rewriting the framework.

The [Sato2012 experimental parent](https://doi.org/10.1107/S1600536812035040) has a16-atom experimental basis; the cached MP parent has32 atoms/eight Li sites. CP18's full-species, scaled prototype correspondence and explicit basis crosswalk are retained. The volume-per-atom difference is about4.05%, so this is a phase/prototype correspondence, not identical coordinates. Apply2×2×1 to the32-atom MP basis, not blindly to the16-atom experimental basis. Independent endpoint preparation must use a newly accepted common cell and rebuild site/image mappings after relaxation.

The127-atom Li31Mn16Si16O64 model removes one neutral Li from128 atoms/32 Li sites. Nominal vacancy fraction1/32 gives Li1.9375MnSiO4; it does not establish experimentally stable SOC. Formal charge accounting leaves one oxidation hole relative to the all-Mn(II) reference, but its localization on Mn/O or mixed polaron character must be calculated. NELECT requires actual chosen PAW valences. Existing parent hull data or average insertion voltage do not establish finite-SOC phase stability, cycling stability or synthesizability. Treat any eventual intrinsic mobility as conditional on a justified phase/ensemble.

Reuse the four CP18 collinear magnetic seed classes at native Mn indices8–11:FM,ferrimagnetic,and two AFM trials. They are initializations, not measured ground states or a room-temperature ensemble. MAGNDATA1.78 concerns **P21/n**,not this Pmn21 polymorph; its order must not be transferred. Protocol choice must record XC,possible U,PAW identities,spin/occupation settings,cutoff,k mesh,smearing,energies,forces and local moments. Do not silently combine a new magnetic/+U cohort with old benchmark barriers.

| Stage | Required first-reference evidence |
|---|---|
| Phase/parent | Exact basis/permutation,chemical state and conditional stability scope |
| Electronic/defect | Coherent32-atom benchmark,charge count,magnetic/polaron states |
| Stable basins | Independent127-atom IS/FS relaxations and electronic-state checks |
| One pathway | Native Li3→5,image(0,0,0);vacancy travels5→3;new coherent directional CI-NEB |
| Reverse check | Common saddle and compatible endpoint energies/path/state |
| Spectra | Full compatible IS/FS/TS Hessians,translations and reaction mode |
| Prefactor | Explicit classical Vineyard or harmonic-TST convention,not a guessed frequency |
| Balance | State free energies/degeneracies and directional rates consistent |
| Network decision | Mechanism closure and state splitting before future KMC |

Both archived five-image references were re-read from the already cached DFT ZIP and their member hashes verified. Path3→5 has sampled forward0.49302689 eV,reverse0.49726921 eV;path4→6 has forward0.75049143 eV,reverse0.75053472 eV. These are archived profile diagnostics, not accepted new saddle barriers. Existing endpoint Cartesian force maxima around0.0756–0.0971 eV/Å do not meet the proposed CP18 stable-basin force target0.005 eV/Å. Retain the tighter CP18 endpoint and final CI force targets0.005 eV/Å and proposed barrier-sensitivity target0.01 eV, rather than silently weakening to CP22E's general planning examples. Numerical SCF/mesh/cutoff choices still require a benchmark; none is invented here. The source image count is not a convergence test.

At4.5 Å there are six geometric orbits/320 directed candidate events; two have archived references and four are missing:0→2(0,0,0),0→4(0,0,0),0→4(1,0,0),0→6(0,−1,0). The short hop is3.176655 Å;the cross-layer hop is4.399257 Å;the two other hops are about4.463 Å. These are topology priorities, not assigned rates. The exact-reference graph's winding rank remains0. Re-enumerate after accepted relaxation; ideal geometric equivalence does not approve energetic,magnetic,polaron or spectrum reuse.

For a common saddle,

\[
E_a^{i\to j}=E^\ddagger-E_i,\quad E_a^{j\to i}=E^\ddagger-E_j,\quad
E_a^{i\to j}-E_a^{j\to i}=E_j-E_i.
\]

Classical harmonic Vineyard TST requires consistent stable frequencies and units:

\[
\nu^*_{i\to j}=\frac{\prod_{n=1}^{378}\nu_{i,n}}{\prod_{n=1}^{377}\nu^\ddagger_n},\qquad
k_{i\to j}=\nu^*_{i\to j}\exp[-(E^\ddagger-E_i)/(k_BT)].
\]

Three common translations and the saddle's one unstable reaction mode are handled explicitly. Compatible reverse rates require the final minimum spectrum as well, unless equivalence is physically established. Alternatively use free-energy TST with a defined dividing-surface convention;do not double-count vibrational contributions. Detailed balance requires \(\pi_i k_{ij}=\pi_j k_{ji}\);degeneracy must use the same state convention. No frequencies,prefactors or rates were calculated.

**Resource basis:**127×3=381 Cartesian degrees of freedom;central differences require762 displaced-force evaluations per displacement size and state. Two sizes0.01/0.02 Å give1524 per Hessian;0.03 Å is conditional on sensitivity. IS+saddle costs3048;**IS+FS+saddle costs4572** without unapproved endpoint reuse. Stable minima require378 stable modes plus three translations;a first-order saddle377 stable,one unstable,three translations. Reference forces,relaxations,NEB iterations,SCF failures and additional states are extra. The old10668-force six-saddle campaign assumes unapproved state reuse and is not an approved budget. Hardware hours cannot be estimated without timing.

Expected outputs include original input identities,relaxation/SCF/NEB histories,per-image energies and forces,endpoint/site mappings,Hessians,eigenvectors,mode classifications and convergence analyses. Acceptance dependencies are explicit in the manifest;no launch-ready INCAR/POTCAR/job scripts were created. Highest-value next calculation is the small electronic benchmark followed by independent vacancy endpoint relaxations,not a full phonon/network campaign.
''')
    report('Microstructure_Linkage_Readiness','Microstructure linkage remains separate',r'''
**No artificial atomic-to-microstructure join; RVE qualification remains NO-GO.** CP22A–22C artifacts and specimen-level conclusions are preserved. FP-DeErr pathways and the Li2MnSiO4 pilot have no exact correspondence to NLR NMC532 or unmatched NMC811. The [updated registry](microstructure_linkage_readiness_registry.csv) retains nine independent requirements and explicitly prohibits artificial joins.

Required evidence remains exact composition/polymorph,physical specimen/batch,particle geometry and size distribution,crystallographic orientations,grain-boundary chemistry and transport,SOC,temperature,and compatible atomic/particle transport definitions and uncertainties. Spatial crops of one specimen are not independent materials. A larger image volume does not establish a qualified representative volume or supply missing specimen correspondence.

Migration barriers,collective ionic mobility,tracer/chemical diffusion and effective electrode conductivity must remain distinct. For a qualified collective charge-diffusion tensor,\(\boldsymbol\sigma=nq^2\mathbf D_\sigma/(k_BT)\),but neither n nor \(\mathbf D_\sigma\) can be invented from an unmatched path/image pair. In the conditional single-vacancy fixed-exchange127-atom model,\(\mathbf D_{\sigma,Li}=\mathbf D_v/31\);this identity is not a general tracer-diffusion substitution and is not an experimental conductivity label.

Future integration needs accepted phase/SOC-resolved atomic kinetics plus matched specimen anisotropy,interfaces and morphology. No new microstructure analysis or physical transport calculation was run here.
''')
    decisions=pd.DataFrame([
      [1,'Sufficient recovered provenance among93','0 fully;93 partial;93 author-clarification flags'],
      [2,'Resolution of11 possible overlaps','10 approximate;1 unresolved;0 identity-certified or cleared;all11 excluded'],
      [3,'Strict external FP Li records','0'],
      [4,'Conditional cross-protocol stress test','Defensible in principle;mandatory path/input/independence gates still open;0 admitted'],
      [5,'Exact source cathode phases verified','0'],
      [6,'Rechargeable-cathode relevance','4819|17,247216|199,99619|1:family follow-up only;Chevrel/SOC and silicate symmetric-cell leads remain secondary'],
      [7,'Li2MnSiO4 first directional NEB','NO-GO until coherent electronic/defect state and independent stable basins'],
      [8,'Before real-material KMC','Accepted states/energies,saddles,spectra,prefactors,balance,complete periodic mechanisms,finite-cell/truncation and carrier convention'],
      [9,'Highest-value acquisition/calculation','Original FP input/edge/history bundle and exact CIFs;then32-atom protocol benchmark plus127-atom IS/FS relaxation'],
      [10,'Microstructure evidence missing','Exact phase/specimen/SOC/T,particle geometry/orientation,grain boundaries and matched transport quantities']],columns=['No.','Required decision','Answer'])
    report('Go_NoGo_Decision','Final gate decisions',table(decisions)+'''

**GO:**review recovered evidence,unsent request draft and staged calculation specification. **NO-GO:**external predictions/refits,cathode-subset admission,first physical NEB,physical spectra/rates,KMC and microstructure fusion. No jobs/messages/commits/pushes were executed. Stop for review.

Verification and actual elapsed time: [verification_tests.json](verification_tests.json),[preservation_verification.json](preservation_verification.json),[execution_summary.json](execution_summary.json). Protected CP17–22E artifacts and current HEAD are verified byte-for-byte against the new baseline. Source and artifact hashes are recorded in the two provenance manifests.
''')

def notebook():
    # All notebook cells are review-only; source-derived outputs are built by the
    # scripts before execution, not by hidden model or physical simulation calls.
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md('''# Checkpoint 22F — DFT provenance and cathode qualification
**UIUC senior design review · preparation only.** No training,inference,DFT/NEB/phonon,MD/KMC,contact,commit or push.

This notebook documents every CP22F workstream and points to preserved inputs and reproducible scripts. Earlier checkpoints and notebooks remain unchanged. Review the [executive report](Checkpoint22F_Executive_Report.md) and [ten final decisions](Checkpoint22F_Go_NoGo_Decision.md).'''),
      code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image, Markdown
P = Path.cwd()
assert (P / 'metadata_recovery_matrix_93.csv').exists()
def csv(name): return pd.read_csv(P / name)
def js(name): return json.loads((P / name).read_text())
summary = pd.DataFrame([
    ['Recovery candidates', 93], ['Fully recovered', 0], ['Partially recovered', 93],
    ['Flagged overlaps', 11], ['Identity-cleared overlaps', 0],
    ['Strict external admissions', 0], ['Conditional admissions', 0],
    ['Exact cathode phases', 0], ['Accepted physical rates', 0]
], columns=['Audit result', 'Count'])
display(summary)
assert js('provenance_recovery_summary.json')['fully_recovered'] == 0'''),
      md('''## A — What was actually recovered
`retrieve_sources.py` records bounded public requests and failures;`recover_deposit_header.py` reads at most16 KiB of a compressed metadata prefix. It does not download another reference archive. `reconcile_source_scope.py` reproduces106 material groups and9 nominal-species-absence paths/five ICSDs from the preserved local archive. These are different from CP22E's17 normalized-fraction discrepancies.

Global manuscript-derived settings remain separate from per-record evidence. Neither seven final images nor Cartesian force norms establish original NEB convergence. The separate public static-on-FP generator is not the original DFT-NEB protocol. See [93-path report](Checkpoint22F_93_Path_Provenance_Recovery.md).'''),
      code('''display(csv('documented_material_count_reproduction.csv'))
display(csv('sourcewide_protocol_recovery.csv')[['setting', 'published_value', 'per_run_verified']])
m = csv('metadata_recovery_matrix_93.csv')
assert len(m) == 93 and m.source_record_id.is_unique
display(m[['source_record_id', 'recovery_class', 'author_clarification_required',
           'original_DFT_edge_input_recovered', 'per_run_SCF_and_NEB_convergence_verified']].head(8))
display(csv('record_provenance_evidence_registry.csv').evidence_scope.value_counts().rename_axis('Evidence scope').to_frame('Field-record entries'))'''),
      md('''## B — Parent/path overlap
`adjudicate_overlap.py` uses the actual moving atom,full species,explicit cell/site mappings,certified periodic distances and separate strain/site-residual gates. Endpoint union is only a screening construction. Ten approximate relationships and one unresolved path give **zero identity-cleared cases**. All11 stay excluded;the future eight-group/30-path LiTraj exclusion plan is not executed. No barrier labels are merged.'''),
      code('''display(csv('parent_overlap_adjudication.csv'))
display(Image(filename=str(P / 'figures/CP22F_01_evidence_and_overlap.png')))
display(Markdown((P / 'figures/CP22F_01_evidence_and_overlap_caption.md').read_text()))'''),
      md('''## C — Exact cathode-phase qualification
`qualify_records.py` retains a separate eight-lead literature registry and path-level crystallographic crosswalk. The recovered alpha-I LiVOPO4 paper supports synthesis/cycling at family level;its Li2 table cannot replace parent/source coordinates. Li6CuB4O10 remains a rechargeable-family lead. Li6VCl8 is a primary thermal cathode,LLZO an electrolyte,LiTiPO5 a modified-conductor framework,and Li2VSiO5 mainly an anode lead. Chevrel fractional occupancies do not certify the ordered source SOC.

No formula or space-group-only match enters the verified subset. Every DOI and accessible local paper/hash is recorded in the registry. See [phase report](Checkpoint22F_Cathode_Phase_Qualification.md).'''),
      code('''display(csv('family_literature_registry.csv')[['icsd_id', 'formula_lead', 'family_role_classification', 'primary_DOI']])
display(csv('exact_crystallographic_phase_crosswalk.csv')[['pathway_key', 'exact_source_phase_match', 'verified_cathode_subset_eligible']])
assert csv('verified_cathode_subset.csv').empty'''),
      md('''## D — Two future test routes
Strict validation remains blocked. The frozen conditional policy may tolerate missing run metadata only **after exact path correspondence,legitimate pre-target inputs and training-parent protection are verified**. It must be called a published-source,cross-protocol DFT stress test. It cannot establish experimental conductivity,same-protocol accuracy or cathode-design qualification. No route is executed here;current admissions remain0.'''),
      code('''policy = js('conditional_external_test_admission_specification.json')
display(pd.DataFrame({'Mandatory gate': policy['mandatory_gates']}))
assert not policy['execution_authorized'] and policy['current_admitted_records'] == 0'''),
      md(r'''## E — First Li2MnSiO4 reference and underlying physics
`prepare_pilot.py` verifies the two existing cached five-image DFT members,then maps nine specification stages onto the existing14-step queue. The127-atom model has31 Li ions and1/32 nominal vacancy;experimental SOC remains unknown. Qualify the32-atom electronic/magnetic cohort and independently relaxed vacancy endpoints before NEB. No P21/n magnetic order is transferred to Pmn21.

For a common saddle,$E_a^{i\to j}-E_a^{j\to i}=E_j-E_i$. Classical Vineyard TST gives
$$\nu^*_{i\to j}=\frac{\prod_{n=1}^{378}\nu_{i,n}}{\prod_{n=1}^{377}\nu^\ddagger_n},\qquad
k_{i\to j}=\nu^*_{i\to j}\exp[-(E^\ddagger-E_i)/(k_BT)].$$
Three common translations and the one saddle unstable mode are treated explicitly. The final minimum spectrum is needed for compatible reverse prefactors unless physical equivalence is approved. Balance requires$\pi_i k_{ij}=\pi_j k_{ji}$ under one state/degeneracy convention. A highest sampled image is not a verified saddle;no guessed prefactor or rate is generated.

Reuse CP18's proposed0.005 eV/Å endpoint/CI force targets and0.01 eV barrier sensitivity. Mesh,cutoff,U,charge/spin localization and hardware timing need benchmarks;the manifest does not invent them.'''),
      code('''display(csv('pilot_existing_reference_verification.csv'))
display(csv('Li2MnSiO4_first_pilot_calculation_manifest.csv')[['stage_id', 'existing_queue_ids', 'purpose', 'depends_on', 'launch_ready']])
display(Image(filename=str(P / 'figures/CP22F_02_pilot_resource_scope.png')))
display(Markdown((P / 'figures/CP22F_02_pilot_resource_scope_caption.md').read_text()))
assert js('pilot_readiness_summary.json')['IS_FS_TS_two_size_evaluations'] == 4572
assert not js('pilot_readiness_summary.json')['NEB_launch_ready']'''),
      md('''## Microstructure,limits and recorded changes
Updated `microstructure_linkage_readiness_registry.csv` keeps exact phase/specimen,particle geometry,orientation,grain boundaries,SOC/T and compatible transport quantities mandatory. NLR NMC532,NMC811,FP-DeErr and Li2MnSiO4 remain separate;RVE remains NO-GO.

New artifacts are confined to CP22F:source receipts/documentation,species/material-count reconciliation,93-path evidence matrix,15-pair overlap audit,eight-lead phase crosswalk,frozen conditional policy,unsent author draft,pilot/input/missing-input registries,eight reports,two figures,this notebook,verification and provenance manifests. `.gitignore` excludes only transient runtime/cache files;reviewable CSVs,reports,figures and sources are retained. No previous checkpoint or model state changed.

Public access failures and missing original inputs are documented rather than inferred. Read [execution_summary.json](execution_summary.json) for actual elapsed time,failures and incomplete tasks,and [verification_tests.json](verification_tests.json) for checks. **Stop for review.**'''),
      code('''display(csv('updated_missing_input_registry.csv')[['workstream', 'stage_or_population', 'missing_input']])
assert not csv('metadata_recovery_matrix_93.csv').strict_external_admitted.any()
assert not csv('microstructure_linkage_readiness_registry.csv').artificial_join_allowed.any()
print('Review complete: 0 predictions, 0 physical simulations, 0 contacts, no commit/push.')''')]
    for cell in cells:
        if cell.cell_type=='markdown':cell.source=polish(cell.source)
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python3 (review only)','language':'python'},
         'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22F','scope':'evidence qualification only'})
    nbf.write(nb,OUT/'Checkpoint22F_Review.ipynb');return nb

def execute():
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    runtime=OUT/'runtime';runtime.mkdir(exist_ok=True)
    os.chdir(OUT)  # short relative IPC address avoids macOS Unix socket limits
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,
      ip='runtime/k',connection_file=str(runtime/'kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    nb=nbf.read(OUT/'Checkpoint22F_Review.ipynb',as_version=4)
    client=NotebookClient(nb,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km)
    start=datetime.now(timezone.utc).isoformat()
    history_file=OUT/'notebook_execution_history.json'
    history=json.loads(history_file.read_text()) if history_file.exists() else ([json.loads((OUT/'notebook_execution.json').read_text())] if (OUT/'notebook_execution.json').exists() else [])
    try:
        client.execute(env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        nbf.write(nb,OUT/'Checkpoint22F_Review.ipynb')
        result=dict(started_UTC=start,finished_UTC=datetime.now(timezone.utc).isoformat(),
            executed=True,code_cells=sum(c.cell_type=='code' for c in nb.cells),
            errors=sum(o.output_type=='error' for c in nb.cells if c.cell_type=='code' for o in c.outputs),
            transport='IPC',scope='read-only review tables/figures;no physical or model execution')
        dump('notebook_execution.json',result);history.append(result);dump(history_file.name,history)
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)

def main():
    a=argparse.ArgumentParser();a.add_argument('--execute',action='store_true');args=a.parse_args()
    if args.execute:execute()
    else:figures();reports();notebook()
if __name__=='__main__':main()
