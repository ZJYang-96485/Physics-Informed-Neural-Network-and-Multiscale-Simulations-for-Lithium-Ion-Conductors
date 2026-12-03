"""Eight reports,two UIUC source/estimate figures and a review-only notebook."""
import os,sys,json,argparse,hashlib,re
from pathlib import Path
OUT=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'runtime/matplotlib'))
os.environ.setdefault('IPYTHONDIR',str(OUT/'runtime/ipython'))
os.environ.setdefault('JUPYTER_RUNTIME_DIR',str(OUT/'runtime/jupyter'))
os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import nbformat as nbf
from common import ROOT,G,now,dump
from integrate_wsl_diagnostics import evaluate,render
NAVY='#13294B';ORANGE='#E84A27';GREY='#707372'
def csv(n):return pd.read_csv(OUT/n)
def js(n):return json.loads((OUT/n).read_text())
def table(d):return d.to_markdown(index=False)
def polish(text):
    parts=re.split(r'(`[^`]*`|https?://[^\s)>]+|\]\([^)]+\)|\\\[.*?\\\]|\\\(.*?\\\)|\$\$.*?\$\$|\$[^$]*\$)',text,flags=re.S)
    words='a|all|apply|at|coherent|for|independent|path|the|across|among|angle|around|common|covers|electronic|energy|exchange|existing|force|forward|fraction|identifies|indices|is|not|old|other|page|permit|plus|records|remains|residual|reverse|saddle|smearing|stable|strain|targets?|then|through|travels|versus|from|of|over|requires?|costs?|gives?|sizes?|maximum|about|and|after|before|each|only|with|has|steps|reproduces?|first|three|two|one|table|original|exact|nonzero|retain|into|atom|Ry|Ueff|consider|contains|both|count|same|here|bounded|nor|confirms|including|fractional|suggested|static|target|floor|nominal|published|give|preserved|convention|proposed|SCF'
    for i in range(0,len(parts),2):
        s=re.sub(r'([,;:])(?=[A-Za-z])',r'\1 ',parts[i])
        s=re.sub(r'\b('+words+r')(?=\d)',r'\1 ',s,flags=re.I)
        s=re.sub(r'(?<=\d)(?=[a-z]{3,}\b)',' ',s)
        s=re.sub(r',(?=\d)',', ',s)
        for before,after in {
            'hostmemory':'host memory','nativecode':'native code',
            'exactSSSP':'exact SSSP','actualQE':'actual QE','actualWSL':'actual WSL',
            'QE7.6':'QE 7.6','SSSP1.3.0':'SSSP 1.3.0','RTX5080':'RTX 5080',
            'GBRV40':'GBRV 40','NVHPC25.3':'NVHPC 25.3','CUDA12.8':'CUDA 12.8',
            'ZVAL4':'ZVAL 4','O6':'O 6','the±':'the ±','to127':'to 127','in22H':'in 22H'
        }.items():
            s=s.replace(before,after)
        s=re.sub(r'([;:])(?=\d)',r'\1 ',s)
        s=re.sub(r'\.(?=\d{2,3}atom\b)', '. ',s)
        s=s.replace('127atom','127-atom').replace('32atom','32-atom')
        s=s.replace('),[', '), [')
        parts[i]=s
    return ''.join(parts)
def report(name,title,body):
    (OUT/f'Checkpoint22H_{name}.md').write_text('# Checkpoint 22H — '+title+'\n\n'+polish(body.strip())+'\n')
def figure(fig,name,caption):
    (OUT/'figures').mkdir(exist_ok=True)
    for suffix in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{suffix}',dpi=300,bbox_inches='tight',facecolor='white')
    plt.close(fig);(OUT/'figures'/f'{name}_caption.md').write_text(polish(caption)+'\n')
def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':NAVY,'axes.labelcolor':NAVY,
      'axes.titlecolor':NAVY,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    d=csv('coherent_PP_set_comparison.csv');labels=['Original\nPSLibrary','Author-suggested\nPSLibrary','SSSP 1.3.0\nefficiency','SSSP 1.3.0\nprecision','GBRV\nreview floor']
    x=np.arange(len(d));fig,axes=plt.subplots(1,2,figsize=(10.6,3.8),layout='constrained')
    for ax,column,title,color in [(axes[0],'maximum_wfc_Ry','A   Wavefunction cutoff',NAVY),(axes[1],'maximum_rho_Ry','B   Density cutoff',ORANGE)]:
        ax.bar(x,d[column],color=color,width=.6)
        for i,v in enumerate(d[column]):ax.text(i,v*1.02,f'{v:.1f}',ha='center',va='bottom',fontsize=9)
        ax.set_xticks(x,labels,fontsize=8);ax.set(ylabel='Cutoff (Ry)',title=title,ylim=(0,d[column].max()*1.22))
        ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    figure(fig,'CP22H_01_cutoff_policies',
      'Five complete four-element policy comparisons. PSLibrary values are header recommendations; SSSP values are published 1.3.0 exact-file set recommendations; the GBRV review floor65/780 Ry is a conservative proposal informed by the exact Mn file,not its zero-valued legacy header or a validated full-material result. The nominal author GBRV40/200 target remains separate. SSSP efficiency/precision use identical four files here;only cutoff policies differ. No cutoffs were converged in this checkpoint. Source: coherent_PP_set_members.csv and coherent_PP_set_comparison.csv.')
    e=csv('resource_estimation_framework.csv');e=e[e.structure.eq('parent32')]
    fig,ax=plt.subplots(figsize=(8.8,3.9),layout='constrained');w=.34
    ax.bar(x-w/2,e.wfc_basis_scale_vs_original_same_cell,w,color=NAVY,label='Wavefunction basis scale')
    ax.bar(x+w/2,e.density_grid_scale_vs_original_same_cell,w,color=ORANGE,label='Density-grid scale')
    ax.axhline(1,lw=.8,ls='--',color=GREY);ax.set_xticks(x,labels,fontsize=9)
    ax.set(ylabel='Asymptotic scale relative to original policy',title='Different cutoff terms produce different cost trends',ylim=(0,5.0))
    ax.legend(frameon=False,fontsize=9,loc='upper left');ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    figure(fig,'CP22H_02_basis_scaling',
      'Theoretical Ecut^(3/2) scaling at fixed cell and electron-count assumptions. This is neither measured GPU memory nor runtime. SSSP efficiency has a smaller wavefunction basis but about2.62 times the original density-grid scale. Precision is about4.27 times the density scale. FFT rounding,augmentation,extra bands,spin imbalance,diagonalization,MPI pools and device workspaces are excluded. No RTX5080 fit or overnight completion is inferred. Source: resource_estimation_framework.csv;actual WSL/build and timing remain pending.')

def reports():
    d=csv('coherent_PP_set_comparison.csv');ids=csv('full_PP_identity_registry.csv');q=js('qualification_summary.json')
    compact=d[['set_id','maximum_wfc_Ry','maximum_rho_Ry','parent32_electrons','pristine128_electrons','defect127_electrons']]
    report('Executive_Report','Full pseudopotential qualification and pending WSL verification',f'''
**CONDITIONAL — source/PP and QE protocol preparation is completed; actual WSL2 environment verification is pending. No physical calculation is authorized.** The user postponed the diagnostic until tomorrow and requested that independent qualification continue. The [collector](collect_wsl_diagnostics.py), [return instructions](WSL_DIAGNOSTIC_INSTRUCTIONS.md) and [JSON importer](integrate_wsl_diagnostics.py) are ready. No remote connection,credential inspection,installation,SCF,atomic test,relaxation,NEB,phonon,MD/KMC,ML fit,commit or push was performed.

The actual starting HEAD is `c8c66c221e7d1bf73083330ddaf0e2f746a0745d`,with a clean worktree. CP17–22G remain unchanged. All new files are confined to CP22H; full UPFs are in its **ignored local cache**,with exact paths and full SHA256s in the [identity registry](full_PP_identity_registry.csv). No payload is staged or tracked.

**New source findings:** all four CP22G candidates now have complete identities and static radial/orbital/beta/augmentation audits. Fourteen complete file instances cover five full-set policies. Two same-name Si/O files from today's official QE server fail the published SSSP checksums. The exact canonical copies were recovered from a streamed SSSP1.3.0 archive; its complete checksum and the retained individual-member checksums pass. Neither the full archive nor unrelated member payloads were retained. No source record was relabeled as equivalent from its filename.

The [author's PSLibrary recommendations](https://dalcorso.github.io/pslibrary/PP_list.html) favor Li-sl and Si-nl variants and retain Mn0.3.1; they explicitly warn about Mn1.0.0 magnetic moments in MnSi. The new author-suggested all-PAW set is a defensible alternative to the original high-cutoff set. [SSSP1.3.0](https://archive.materialscloud.org/records/rcyfm-68h65) efficiency and precision use identical exact Li/Mn/Si/O files here,with different recommendations;they are not two independent PP validation datasets.

{table(compact)}

SSSP efficiency is the **best-supported primary candidate for later review**,because its exact files are linked to curated published validation. It is not selected merely for a low cutoff:65/780 Ry lowers wavefunction cost relative to the original102.5/410 policy but increases density-grid scale by about2.62. The fully scalar-relativistic author-suggested PAW set remains an alternative cohort. Hardware practicality,oxide/+U transferability and numerical convergence remain untested;the proposal can be revised with explicit versioning after actual resource evidence.

Both candidate Mn files contain nonzero3d atomic wavefunctions,l=2 beta projectors,and3s/3p semicore states. This meets static prerequisites for an `ortho-atomic` proposal,not an actual QE/GPU force test. PBE control,Ueff3 and5 eV remain sensitivity cases. No VASP/QE U equivalence,ground-state proof,exact per-file ghost-free certificate or Li2MnSiO4 convergence is claimed.

The [frozen proposal](frozen_protocol_proposal.json) includes the exact four-file hashes,electron counts,dual cutoffs,spin aliases,meshes,SCF/smearing proposals and unchanged CP22G numerical acceptance. Actual binary/version/build,GPU/hostmemory,MPI,storage and execution approval remain pending. Neither the32-atom benchmark nor127-atom feasibility is qualified for execution tonight.

Review the [executed notebook](Checkpoint22H_Review.ipynb),eight reports,[source evidence](PP_validation_evidence_registry.csv),[tests](verification_tests.json),[preservation verification](preservation_verification.json) and [actual elapsed record](execution_summary.json). Stop for review. Tomorrow ingest the full WSL JSON and assess whether a bounded32-atom benchmark can be requested;the importer cannot authorize it.
''')
    # Update the same environment report;no duplicate tomorrow-report file.
    env=js('QE_build_manifest.json');render(env)
    report('Pseudopotential_Qualification','Complete identities,licenses and static UPF contents',r'''
**All four original CP22G files have complete SHA256 identities;14 complete file instances are audited in total.** [Full identities](full_PP_identity_registry.csv) distinguish source URL,retrieval time,full MD5/SHA256,exact ignored path,format and source instance. Prefix hashes are not used as identities. Payload files remain in `local_upf_cache/`,which Git ignores. Research acquisition is permitted by the [PSLibrary author's GPL statement](https://dalcorso.github.io/pslibrary/) and [GBRV author license](https://www.physics.rutgers.edu/gbrv/),with exact family terms in the retained SSSP license:PSLibrary GPL2-or-later,GBRV GPL3. SSSP metadata is CC-BY4.0;that does not replace constituent PP licenses. No restricted payload or licensed VASP data was obtained.

`audit_UPFs.py` parses complete XML UPF2 and legacy multi-root UPF1. The [static audit](complete_UPF_static_audit.json) preserves full headers,generation descriptions,atomic reference orbitals,beta metadata and augmentation structure. It checks radial meshes and finite nonzero atomic/beta arrays,declared wavefunction/projector counts,local potentials and radial densities. These are format/content integrity checks,not an atomic DFT calculation,positive-overlap/ghost test or proof of chemical accuracy.

Original Li-s has three valence electrons,including1s semicore;the author-suggested Li-sl retains those electrons with a different augmentation/local construction and lower header cutoffs. Both Mn candidates explicitly retain3s/3p semicore and nonzero3d radial orbitals. Si has ZVAL4 and O6. Every compared quartet therefore gives196/784/781 electrons for32/128/127 atoms. Use ZVAL for charge accounting,not the sum of fractional atomic generation occupations. For example,the GBRV Mn reference has fractional4s occupation;it is not a computed Mn oxidation state in the oxide.

All candidate files encode PBE. The parser recognizes the explicit `PBE` name and both `SLA PW PBX PBC` and legacy `SLA PW PBE PBE` component notation;PBEsol and LDA remain different functionals. PSLibrary files are scalar relativistic. GBRV Li/O are explicitly nonrelativistic while Mn/Si are scalar relativistic;SSSP's exact quartet contains nonrelativistic Li with scalar-relativistic other elements. This is recorded curated light-element treatment,not a false claim that every member is scalar relativistic. It remains part of the protocol fingerprint. Raw legacy type `US` and XML `USPP` both mean ultrasoft;the PAW formalism is kept distinct.

The source gives generator/version and reference configurations;PSLibrary embeds generation input. Publication and author-library tests are recorded separately from static content. Some zero legacy cutoff fields mean **not supplied**,not zero required energy. Published SSSP recommendations and the explicitly proposed GBRV review floor are kept separate from headers. Current regenerated Si/O and pinned archived copies share filenames but different bytes;the [SSSP crosswalk](SSSP_exact_identity_crosswalk.csv) prevents false validation transfer.

Published scope matters. [Dal Corso (2014)](https://doi.org/10.1016/j.commatsci.2014.07.043) describes PAW/ultrasoft construction and elemental lattice tests; [Garrity et al. (2014)](https://doi.org/10.1016/j.commatsci.2013.08.053) compare ultrasoft libraries against all-electron results. [Prandini et al. (2018)](https://arxiv.org/html/1806.05609v2) test multiple solid-state observables and explain band-based ghost screening up to 10 eV above the Fermi level. Their general method does not supply an exact-file ghost certificate here. It also explains why wavefunction and charge-density cutoffs both matter. The 2018 method and pinned 1.3.0 file recommendations are separate evidence sources. GBRV Li/Mn have the same exact bytes in both their family cohort and SSSP; this file-level evidence is retained even outside an SSSP policy row.

Known source limitations include Mn1.0.0 magnetic-moment problems in MnSi,which motivates retaining the suggested0.3.1 variant;this is not an observed defect in the0.3.1 file or a Li2MnSiO4 result. No exact energy-window ghost-free certificate was recovered for every file. The source literature offers broad elemental/compound/EOS/band/phonon tests,but these do not certify the present magnetic/polaron/PAW-force cohort. The [license registry](license_provenance_registry.csv),[orbital audit](header_valence_orbital_audit.csv) and [evidence table](PP_validation_evidence_registry.csv) keep these levels separate. All files remain conditional for physical execution.
''')
    report('Alternative_PP_Comparison','Five coherent policy comparisons',f'''
**Recommend the exact SSSP1.3.0 PBE efficiency quartet as the primary later-review candidate,with the author-suggested PSLibrary all-PAW quartet as an alternative. Neither is approved.** This recommendation prioritizes reproducible published identity and curated validation while retaining a resource tradeoff and a same-family comparator. It is not a selection of independent soft files or a claim of best oxide accuracy.

{table(compact)}

The original PSLibrary quartet is preserved as a source baseline. The author-suggested quartet replaces Li-s with Li-sl and Si-n with Si-nl,while retaining the recommended Mn0.3.1 and O1.0.0. Its max header values are about49.68/324.74 Ry. Those are still atomic/header recommendations,not observed solid-state convergence. The author's explicit selection guidance supports the combination;lower cost alone does not establish transferability.

SSSP efficiency and precision contain **the same exact four files** in this comparison:GBRV Li1.4/Mn1.5,PSLibrary Si ultrasoft1.0.0 and O PAW0.1. Their exact MD5s were matched,including canonical recovery of the two same-name mismatches. Published recommendations give65/780 and90/1080 Ry respectively. A mixed PAW/ultrasoft combination is intentional within the published curated set;functional and relativistic details remain explicit. The retained record pins version1.3.0 and is not presented as an audit of every newer portal release.

The complete GBRV PBE quartet provides an independently documented ultrasoft-family comparator. Author notes describe a nominal40/200 Ry high-throughput target with exceptions and later updates. The exact Mn1.5 file's SSSP recommendations are stricter. The table uses a **proposed conservative review floor65/780**,not a fictitious nonzero legacy header or a validated monofamily oxide setting. Its Li/Si/O requirements still need material convergence.

The [member table](coherent_PP_set_members.csv) contains element-by-element hashes,ZVAL,relativity,cutoffs and evidence scope. Five policy rows represent four unique PP identity quartets;cutoff-policy changes are not extra independent PP validation. Do not compare absolute total energies across quartets or adopt a fallback without a new protocol identity and U assessment. Hardware/build verification and a future approved timing/convergence study must determine practicality before127-atom work. No set is selected merely for the lowest cutoff or a generic precision label.
''')
    report('Hubbard_Projector_Compatibility','Mn correlated orbitals and QE7.6 implementation',r'''
**Both Mn UPFs meet static orbital prerequisites;actual QE/GPU behavior is pending.** The [compatibility matrix](Mn_Hubbard_projector_compatibility.csv) confirms3s/3p reference states,nonzero3d atomic pseudo-wavefunctions,l=2 beta projectors and augmentation. The exact files differ between PSLibrary PAW and GBRV ultrasoft. No parsing/SCF/force calculation was run with the actual WSL binary.

Version-pinned QE7.6 documents from CP22G define `atomic` projectors from atomic orbitals and `ortho-atomic` from Löwdin-orthogonalized atomic orbitals. The latter is the primary proposal. Its occupation matrices depend on PP/projector choice;identical numerical U does not make VASP and QE equivalent. `norm-atomic` normalizes rather than orthogonalizes. `wf` and `pseudo` are different constructions;the latter requires additional all-electron wavefunction information,which cannot be assumed from a beta projector alone. QE7.6 documents forces/stress for atomic,ortho-atomic and pseudo projectors;this is source capability,not verification of the installed GPU executable.

Use collinear spin polarization and the four preserved CP18 seed classes. Different short aliases such as Mn1/Mn2 allow opposite initial moments while retaining one underlying elemental PP hash. Optional localization aliases must receive identical PP,U and projector treatment. Apply the Hubbard correction to **every Mn alias**,not only one label. QE7.6's absolute starting-moment convention preserves the±5 μB initial seeds;these do not fix final moments or prove the magnetic ground state.

`starting_ns_eigenvalue` can initialize orbital occupations,while `Hubbard_occ` sets an initial manifold occupation rather than total electron number. Such seeds must be released and inspected for stable electronic solutions. No O-hole assignment is justified before charge/spin/occupation evidence. Neutral defect electron count781 is conditional on these exact files,not a reason to impose zero final spin.

For simplified rotationally invariant DFT+U,

\[
E_U=\frac{U_{\mathrm{eff}}}{2}\sum_{I\sigma}\operatorname{Tr}[n^{I\sigma}(1-n^{I\sigma})],
\qquad U_{\mathrm{eff}}=U-J.
\]

Retain PBE control,Ueff3 and5 eV as sensitivity cases from CP22G literature. Do not add J/J0 again to these Ueff proposals. Different projector definitions need separate calibration;no chosen U or new linear-response calculation is claimed. Within-U magnetic comparisons and bounded sensitivity precede a coherent parent/endpoints cohort. Source documentation references and exact previous-file hashes are in [input provenance](input_provenance_manifest.csv).
''')
    report('Computational_Feasibility','Resource algebra and missing measurements',r'''
**32-atom and127-atom runtime/GPU fit remain unknown.** No actual WSL binary,device memory,hostmemory,MPI pool layout,storage,SCF timing or allocation is verified. Do not substitute macOS resource measurements. The [resource framework](resource_estimation_framework.csv) is theoretical accounting only.

For a cell volume V in bohr³ and energy cutoff in Ry,the asymptotic plane-wave scale is

\[
N_{\mathrm{PW}}\sim\frac{V}{6\pi^2}E_{\mathrm{cut}}^{3/2}.
\]

An illustrative single-k,single-spin complex128 coefficient term is16×NPW×Nband bytes. The tabulated ceil(Ne/2) band assumption is only a balanced-spin minimum;magnetic imbalance,empty bands and fractional occupations can require more. The asymptotic count itself is an approximation. It is not a rigorous total-memory lower bound or device-fit test.

Excluded allocations include FFT rounding,dense/smooth charge grids,augmentation,diagonalization/workspaces,history/restarts,MPI/GPU-pool duplication and retained k-point wavefunctions. At fixed cutoffs,the128-atom cell has four times the parent volume and roughly four times the bands,so the single-block coefficient scale is about16 times larger. Reduced k-point counts do not automatically reduce peak per-block memory. Four magnetic seeds and U sensitivities should run sequentially;their count is not a justification for concurrent device allocation.

SSSP efficiency gives roughly0.50 times the original wavefunction-basis scale but **2.62 times the density-grid scale**. Precision gives about4.27 times the original density scale. Header-suggested all-PAW cutoffs produce different terms again. Thus a lower wavefunction cutoff does not prove lower total memory or shorter wall time. PAW/ultrasoft operations and SCF convergence can alter relative cost.

The32-atom benchmark,128-atom reference and independent127-atom IS/FS each need measured future costs after explicit authorization. Timing must capture actual spin/+U and PP settings,SCF counts,wall time,peak host/GPU memory and storage. No overnight completion estimate or127-atom feasibility verdict is made. The future8–10-hour target and12-hour hard stop remain conditional and are not started in22H. Phonons and the4,572-force reference campaign remain deferred.
''')
    report('Proposed_Electronic_Protocol','Frozen candidate protocol and preserved acceptance',r'''
**The frozen object is a proposal,not a converged or authorized protocol.** [frozen_protocol_proposal.json](frozen_protocol_proposal.json) supplies the exact SSSP1.3.0 efficiency quartet/full hashes,conditional196/784/781 electron counts,PBE,collinear seeds,ortho-atomic Mn3d proposal and Ueff0/3/5 sensitivity. Actual executable/version/build fields remain null. Full-file identity is verified;oxide transferability and convergence remain untested.

Published65/780 Ry is the proposed starting policy,not a converged cutoff. Tighten wavefunction and density cutoffs separately;the same-file90/1080 precision policy is a possible sensitivity reference if measured resources permit. Compare reciprocal meshes inherited from the MP basis:parent[4,4,2],[6,4,2],[6,6,2] fold to[2,2,2],[3,2,2],[3,3,2] in the2×2×1 cell. These are proposals;rebuild after an accepted parent-cell change. No copied16-atom-cell mesh or silent Gamma-only downgrade is allowed.

Keep CP22G's SCF1e−8/1e−9/1e−10 Ry and Gaussian0.10/0.05/0.03 eV sensitivity proposals distinct from selected settings. `conv_thr` is extensive estimated SCF error,not VASP EDIFF. Fixed occupations need an independently observed insulating electronic branch and valid electron/band count. Use one final smearing/mesh/PP/U/SCF convention for compared IS and FS.

Preserved acceptance:≤1 meV/atom energy change,≤0.001 eV/Å force change under tightening,≤2 meV/formula-unit relative magnetic precision,and final endpoint **maximum atomic force norm≤0.005 eV/Å**. QE's component criterion does not directly establish that norm. The conservative component target0.005/√3 eV/Å corresponds to about1.1227675e−4 Ry/bohr,with a separate vector-norm parser still required. No threshold is claimed achieved.

After actual environment qualification and separate approval:short32-atom timing case;sequential cutoff/SCF/mesh checks;four magnetic seeds;bounded U sensitivity;parent relaxation;rebuild exact defect mappings;independent common-cell IS/FS relaxations;electronic/basin qualification;separate NEB review. Do not average state switching or compare absolute totals across different U/PP cohorts. The author-suggested PSLibrary alternative must be a separately identified cohort.

Remaining approval requirements are explicit:review returned WSL metadata and build correspondence,acknowledge published ghost/transferability limits,accept a concrete bounded32-atom protocol and resource limit,and obtain user authorization. Nothing in22H,including a future importer result,launches physical calculations.
''')
    decisions=pd.DataFrame([
      ['QE7.6 independently verified?','Pending actual WSL executable/build diagnostic;source docs are pinned but are not installed-binary proof.'],
      ['GPU acceleration verified?','Pending model/compute capability,compiler/runtime/driver and nativecode/PTX review;no runtime benchmark.'],
      ['Full original Li/Mn/Si/O identities?','Yes. Complete bytes/SHA256,headers,reference orbitals and static arrays audited.'],
      ['Coherent PBE quartet available?','Yes as conditional candidates;five policies/four identity quartets,exactSSSP canonical linkage.'],
      ['Mn Hubbard projectors compatible?','Static3d/semicore/l2 prerequisites present;actualQE/GPU+U forces untested.'],
      ['Defensible U sensitivity proposal?','Yes:collinear PBE control and Ueff3/5;ortho-atomic proposed,not calibrated or approved.'],
      ['32-atom benchmark ready for approval?','Not yet:actual environment/build/resource evidence and explicit protocol review remain pending.'],
      ['127-atom computational feasibility?','Unknown. Theoretical basis scaling cannot establish GPU fit or completion time.']],columns=['Required decision','Finding'])
    report('Go_NoGo_Decision','Final conditional handoff',table(decisions)+'''

**CONDITIONAL — pseudopotential and QE protocol preparation completed;WSL2 environment verification pending.** This is the maximum authorized outcome tonight. Source identities,static integrity,licenses and comparisons are completed;exact-file ghost/oxide-transferability limits remain explicit. No physical approval is granted and no calculation is launched.

Tomorrow run the retained WSL diagnostic,return its full JSON,and use the integration script to update the existing environment report. Missing or inconsistent fields stay pending. Then review whether a bounded32-atom electronic benchmark can be authorized. No automatic advancement to127 atoms,NEB or phonons occurs.

See [executed notebook](Checkpoint22H_Review.ipynb),[tests](verification_tests.json),[preservation](preservation_verification.json),[artifact hashes](artifact_provenance_manifest.csv) and [actual work record](execution_summary.json). Stop for user review.
''')

def notebook():
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md('''# Checkpoint 22H — QE and pseudopotential qualification
**CONDITIONAL.** Full PP/source investigation is complete;actual WSL2/QE/GPU verification is pending until the user returns the diagnostic. No physical calculations,atomic tests,installation,remote access,models,commit or push.

This notebook documents all22H changes:preservation,public licenses,complete ignored UPFs,legacy/XML integrity,exact-source mismatches and canonical recovery,five coherent policies,Mn projector prerequisites,resource algebra,frozen proposal,WSL collector/importer,eight reports,figures and manifests. CP17–22G remain unchanged.'''),
      code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image, Markdown
P=Path.cwd()
def csv(n): return pd.read_csv(P/n)
def js(n): return json.loads((P/n).read_text())
display(pd.DataFrame([
 ['Original complete PP identities',4],['Complete file instances audited',14],
 ['Complete set policies',5],['Exact archived SSSP files recovered',2],
 ['Physical calculations',0]
],columns=['Qualification item','Count']))
assert js('qualification_summary.json')['status']=='CONDITIONAL'
assert not js('QE_build_manifest.json')['physical_execution_authorized']'''),
      md('''## Full files,licenses and static contents
All payloads remain in the ignored local cache. Full SHA256/MD5 identities replace CP22G prefix-only identity gaps. PSLibrary is GPL2-or-later and GBRV GPL3;SSSP metadata licensing does not replace PP-family terms. LegacyUPF1 and XMLUPF2 are parsed completely,with atomic wavefunctions,beta projectors,augmentation and radial integrity checked. These are static checks,not ghost-state or chemical-accuracy calculations.'''),
      code('''ids=csv('full_PP_identity_registry.csv')
display(ids[['filename','source_instance','ZVAL','pseudo_type','relativity']])
display(csv('header_valence_orbital_audit.csv').query("element=='Mn'")[['PP_id','orbital_label','l','reference_occupation']])
assert len(ids)==14 and ids.full_identity_verified.all()
assert not ids.approved_for_execution.any()'''),
      md('''## Exact SSSP identity matters
Today's official same-name Si/O files differ from the pinnedSSSP MD5s. Two canonical files were recovered by streaming the public archive and retaining only requested members;the full archive checksum and individual identities pass. Same filename does not establish the same tested file. SSSP efficiency and precision use identical quartet identities here,with different cutoff policies.'''),
      code('''cross=csv('SSSP_exact_identity_crosswalk.csv')
display(cross[['SSSP_protocol','element','filename','actual_MD5','exact_published_file']])
display(csv('coherent_PP_set_comparison.csv')[['set_id','maximum_wfc_Ry','maximum_rho_Ry','parent32_electrons','pristine128_electrons','defect127_electrons']])
display(Image(filename=str(P/'figures/CP22H_01_cutoff_policies.png')))
display(Markdown((P/'figures/CP22H_01_cutoff_policies_caption.md').read_text()))'''),
      md(r'''## Mn projectors and physical conventions
Both Mn files contain3s/3p semicore states,nonzero3d atomic orbitals andl=2 beta channels. This supports a static `ortho-atomic` proposal but does not verify the actual WSL GPU executable. All Mn aliases must share one PP hash,Ueff and projector,and every alias must receive the correction. Atomic generation occupations are not oxide occupations or formal oxidation states.

$$E_U=\frac{U_{\rm eff}}{2}\sum_{I\sigma}\mathrm{Tr}[n^{I\sigma}(1-n^{I\sigma})],\qquad U_{\rm eff}=U-J.$$

Retain PBE control,Ueff3 and5 eV as sensitivity proposals. Do not addJ again or assume VASP/QE equivalence. PP/projector changes create a different cohort requiring renewed assessment.'''),
      code('''display(csv('Mn_Hubbard_projector_compatibility.csv')[['filename','pseudo_type','Mn3s_reference_present','Mn3p_reference_present','Mn3d_atomic_wfc_present','ortho_atomic_static_requirements_met','actual_GPU_Hubbard_force_verified']])
proposal=js('frozen_protocol_proposal.json')
display(pd.DataFrame(proposal['proposed_PP_set']))
assert proposal['selected_Ueff_eV'] is None
assert not proposal['physical_execution_authorized']'''),
      md(r'''## Resource estimates are not measured feasibility
At fixed volume, $N_{\rm PW}\sim VE_{\rm cut}^{3/2}/(6\pi^2)$ in bohr/Ry units. The illustrative one-k/one-spin coefficient term omits FFTs,augmentation,extra bands,spin imbalance,workspaces and parallel duplication. It is not total device memory or a completion estimate.

SSSP efficiency's smaller wavefunction basis comes with a larger density grid. Four seeds and U sensitivity should be sequential. No RTX5080 memory or timing is assumed. Preserve CP22G's force-vector criterion and conservative component bound;no convergence result is manufactured.'''),
      code('''display(Image(filename=str(P/'figures/CP22H_02_basis_scaling.png')))
display(Markdown((P/'figures/CP22H_02_basis_scaling_caption.md').read_text()))
r=csv('resource_estimation_framework.csv')
display(r[r.set_id.eq('SSSP130_efficiency')][['structure','conditional_electrons','asymptotic_plane_wave_count_scale','one_k_one_spin_complex128_coefficients_GiB','actual_GPU_memory_known']])
display(pd.DataFrame(proposal['numerical_acceptance'].items(),columns=['Preserved criterion','Value']))'''),
      md('''## Tomorrow's integration and remaining approval gates
The [collector](collect_wsl_diagnostics.py) never invokesQE or probes credentials/network. Run it inside actualWSL using the [instructions](WSL_DIAGNOSTIC_INSTRUCTIONS.md). The importer treats returned JSON as data and updates the same environment report/build manifest. It never authorizes a job. Missing,inconsistent or source-to-binary linkage fields remain pending.

Best-supported primary review candidate:exactSSSP1.3.0 efficiency quartet. Keep the author-suggested scalar-relativistic PAW quartet as an alternative,not a silent fallback. Actual environment/build verification,resource practicality and explicit user approval are still required before a32-atom benchmark.127atom feasibility,SCF/relaxation,NEB and phonons remain unqualified.

All new reports,registries,source receipts,figures,scripts and this executed notebook are retained;only payload/cache files are ignored. No prior checkpoint is changed. Read [final decisions](Checkpoint22H_Go_NoGo_Decision.md),[tests](verification_tests.json),[execution record](execution_summary.json) and [preservation](preservation_verification.json). Stop for review.'''),
      code('''env=js('QE_build_manifest.json')
display(pd.DataFrame(env['checks']))
assert not env['received'] if not (P/'sources/received_wsl_diagnostics.json').exists() else True
assert not env['physical_execution_authorized']
print('Qualification review complete;0 physical calculations and no execution approval.')''')]
    for cell in cells:
        if cell.cell_type=='markdown':cell.source=polish(cell.source)
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python3(review only)','language':'python'},
      'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22H','physical_execution':False})
    nbf.write(nb,OUT/'Checkpoint22H_Review.ipynb')
def execute():
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    (OUT/'runtime').mkdir(exist_ok=True);os.chdir(OUT)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    nb=nbf.read(OUT/'Checkpoint22H_Review.ipynb',as_version=4);start=now()
    try:
        NotebookClient(nb,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km).execute(env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        nbf.write(nb,OUT/'Checkpoint22H_Review.ipynb')
        dump('notebook_execution.json',dict(started_UTC=start,finished_UTC=now(),executed=True,errors=0,
          code_cells=sum(c.cell_type=='code' for c in nb.cells),transport='IPC',physical_or_model_calculations=0))
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');args=p.parse_args()
    if args.execute:execute()
    else:figures();reports();notebook()
if __name__=='__main__':main()
