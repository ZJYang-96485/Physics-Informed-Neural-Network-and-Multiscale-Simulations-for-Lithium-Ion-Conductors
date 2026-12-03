"""Build the ten review reports, UIUC figures and executed CP22E notebook."""
import os,sys,json,re
from pathlib import Path
from preservation import ROOT,OUT,D,dump
sys.dont_write_bytecode=True
os.environ['MPLCONFIGDIR']=str(OUT/'runtime/matplotlib')
os.environ['IPYTHONDIR']=str(OUT/'runtime/ipython')
os.environ['JUPYTER_RUNTIME_DIR']=str(OUT/'runtime/jupyter')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import nbformat

NAVY='#13294B';ORANGE='#E84A27';GREY='#A8A8A8'

def csv(name):return pd.read_csv(OUT/name)
def js(name):return json.loads((OUT/name).read_text())
def table(frame):
    def value(x):
        if pd.isna(x):return 'unavailable'
        if isinstance(x,(float,np.floating)):return f'{x:.4f}'
        return str(x).replace('|',' / ').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(frame.columns)+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+
                     ['| '+' | '.join(value(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None)])

def report(name,title,body):
    (OUT/('Checkpoint22E_'+name+'.md')).write_text('# Checkpoint 22E — '+title+'\n\n'+polish(body.strip())+'\n')

def polish(text):
    text=re.sub(r'\b(All|all|with|at|At|around|only|and|the|The|image|ICSD|original|against|uses|use|are|numerical|identify|to|of|Of|provides|for|has|plus|form|separate|adjudicate|in|a|fraction|rank|Proposed|guessed|remains|excluded|electronic|ionic-energy|assigned|relaxation|passed)(?=\d)',r'\1 ',text)
    text=re.sub(r'(?<=\d)(?=(?:paths|images|identifiers|groups|records|steps|degrees|micrometre|eV)\b)',' ',text)
    text=re.sub(r'(?<![A-Za-z0-9])(\d+(?:\.\d+)?)A\b',r'\1 Å',text)
    text=re.sub(r'(?<=\d)atom\b','-atom',text)
    text=text.replace('0.05/0.05/2degrees','0.05/0.05/2 degrees')
    text=re.sub(r';(?=\S)','; ',text)
    text=re.sub(r',(?=[A-Za-z])',', ',text)
    text=re.sub(r'(?<=[A-Za-z]),(?=\d)',', ',text)
    text=text.replace('independence:source','independence: source').replace(':ICSD',': ICSD')
    text=text.replace('2x2x1','2 × 2 × 1').replace('16FU','16 FU').replace('8FU','8 FU')
    text=text.replace('eV/A','eV/Å')
    text=re.sub(r'(?<=[a-z]):(?=[A-Za-z0-9])',': ',text)
    text=text.replace('NLR252-cubed','NLR 252³').replace('NMC5321-UNCAL','NMC532 specimen 1-UNCAL')
    return text

def save_figure(fig,name,caption):
    for suffix in ['png','svg']:
        fig.savefig(OUT/'figures'/f'{name}.{suffix}',dpi=300,bbox_inches='tight',facecolor='white')
    plt.close(fig)
    (OUT/'figures'/f'{name}_caption.md').write_text(polish(caption)+'\n')

def make_figures(a,t):
    (OUT/'figures').mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':12,
         'axes.labelsize':10,'axes.spines.top':False,'axes.spines.right':False,
         'axes.edgecolor':NAVY,'text.color':NAVY,'axes.labelcolor':NAVY,'svg.fonttype':'none'})
    labels=['Complete seven-image references','Unambiguous source shortest hop','Direct orientation metadata',
            'Complete Li scalar inputs','Strict external admission','Exact external paired BVSE']
    values=[154,148,152,104,0,0]
    fig,ax=plt.subplots(figsize=(8.3,3.8),layout='constrained')
    positions=np.arange(len(labels));ax.barh(positions,values,color=[NAVY,NAVY,NAVY,NAVY,ORANGE,ORANGE],height=.58)
    ax.set_yticks(positions,labels);ax.invert_yaxis();ax.set_xlim(0,174);ax.set_xlabel('Number of pathways (154 source records retained)')
    ax.set_title('Numerical completeness does not establish benchmark admission',loc='left',pad=14)
    for pos,val in zip(positions,values):ax.text(val+2,pos,str(val),va='center',fontweight='bold',color=ORANGE if val==0 else NAVY)
    ax.grid(axis='x',color='#E9E9E9',zorder=0);ax.set_axisbelow(True)
    save_figure(fig,'CP22E_01_admission',
        'Source integrity and feature gates. Counts are separate checks, not a sequential exclusion waterfall; Li-only scalar coverage is104/109 Li paths, whereas other source gates use154. Zero admission is the outcome of CP22E conservative record-level provenance gates, not a zero prediction error. Source: local FP-DeErr reference, published DOI10.6084/m9.figshare.33332610; CP22E path_integrity_audit.csv and pathway_admission_registry.csv.')
    fig,axes=plt.subplots(1,2,figsize=(9.0,3.9),layout='constrained')
    maximum=t[['forward_from_image0_eV','reverse_from_image6_eV']].max(axis=1)
    for flag,label,color in [(False,'Endpoint minimum',NAVY),(True,'Internal minimum',ORANGE)]:
        use=t.internal_minimum.eq(flag);axes[0].scatter(maximum[use],t.loc[use,'profile_range_eV'],s=27,color=color,label=f'{label} (n={sum(use)})',alpha=.8,edgecolor='white',linewidth=.3)
    limit=max(t.profile_range_eV.max(),maximum.max())*1.05;axes[0].plot([0,limit],[0,limit],color=GREY,lw=1,ls='--',zorder=0)
    axes[0].set(xlabel='Larger endpoint-referenced barrier (eV)',ylabel='Profile-energy range (eV)',title='A   Distinct target definitions')
    axes[0].legend(frameon=False,fontsize=8,loc='upper left');axes[0].grid(alpha=.15)
    normal=t[~t.internal_minimum].iloc[len(t[~t.internal_minimum])//2]
    internal=t[t.internal_minimum].copy();internal['gap']=internal.profile_range_eV-internal[['forward_from_image0_eV','reverse_from_image6_eV']].max(axis=1)
    internal=internal.sort_values('gap',ascending=False).iloc[0]
    for row,color,label in [(normal,NAVY,'Endpoint minimum'),(internal,ORANGE,'Internal minimum')]:
        energy=np.array(json.loads(row.energies_eV_json));axes[1].plot(range(7),energy-energy[0],'-o',ms=4,lw=1.6,color=color,label=f'{row.pathway_key}: {label}')
    axes[1].set(xlabel='Ordered DFT image index',ylabel='Energy relative to image 0 (eV)',title='B   Retained source profiles',xticks=range(7))
    axes[1].axhline(0,lw=.7,color=GREY);axes[1].legend(frameon=False,fontsize=7,loc='best');axes[1].grid(alpha=.15)
    save_figure(fig,'CP22E_02_targets',
        'Target reconstruction from the original seven DFT image energies. Six internal minima make max(E)-min(E) larger than both endpoint-referenced barriers. Lines join sampled images for readability; image index is not a physical reaction coordinate, and the highest sampled image is not a verified saddle. No displayed target geometry or energy enters predictive inputs. Source: FP-DeErr DOI10.6084/m9.figshare.33332610; DFT_target_reconstruction.csv.')
    display=a.sort_values(['mobile_ion','source_record_id']).reset_index(drop=True)
    columns=['numerical_profile_reconstruction_valid','source_unique_MIC','conditional_Li_scalar_features_available',
             'per_run_reference_protocol_verified','profile_range_external_validation_eligible','TaskC_exact_BVSE_eligible']
    matrix=display[columns].astype(int).to_numpy();fig,ax=plt.subplots(figsize=(8.6,4.5),layout='constrained')
    ax.imshow(matrix,aspect='auto',interpolation='nearest',cmap=ListedColormap(['#E4E6E9',NAVY]),vmin=0,vmax=1)
    ax.axhline(108.5,color=ORANGE,lw=2);ax.set_xticks(range(len(columns)),['Finite target\nprofile','Unique source\nMIC','Li scalar\ninputs','Per-run\nprotocol','Strict\nvalidation','Exact paired\nBVSE'])
    ax.set_yticks([0,54,108,131,153],['Li: first','Li: middle','Li: last','Na: middle','Na: last'])
    ax.set_title('Path-level availability with Li and Na kept separate',loc='left',pad=14)
    ax.legend(handles=[Patch(facecolor=NAVY,label='Verified for this check'),Patch(facecolor='#E4E6E9',label='Not verified / outside model domain')],loc='upper center',bbox_to_anchor=(.5,-.13),ncol=2,frameon=False,fontsize=8)
    save_figure(fig,'CP22E_03_path_coverage',
        'All154 records remain visible, sorted by mobile ion and source identifier; orange line separates109 Li from45 Na paths. Each column has its own scientific meaning: numerical target reconstruction is not admission, and Na scalar-input blanks indicate the Li-only Task B scope. Full row IDs and failure reasons are in pathway_admission_registry.csv. Source: existing FP-DeErr reference and CP22E audit tables.')

def main():
    q=js('qualification_summary.json');link=js('linkage_summary.json');phase=js('phase_path_diagnostic_summary.json')
    a=csv('pathway_admission_registry.csv');t=csv('DFT_target_reconstruction.csv');integrity=csv('path_integrity_audit.csv')
    make_figures(a,t)
    internal=pd.read_csv(D/'model_metrics_summary.csv')
    internal=internal[internal.task.eq('B')&internal.model_id.isin(['GP','RF','XGB_selected','AIGINN_selected'])][['model_id','group_balanced_mae_eV_mean','mae_eV_mean','rmse_eV_mean','r2_mean']]
    internal.to_csv(OUT/'internal_validation_context.csv',index=False)
    internal_display=internal.rename(columns={'model_id':'Model','group_balanced_mae_eV_mean':'Group MAE (eV)',
      'mae_eV_mean':'MAE (eV)','rmse_eV_mean':'RMSE (eV)','r2_mean':'R²'})
    summary=pd.DataFrame([['Source DFT paths / images','154 / 1,078'],['Li / Na paths','109 / 45'],['ICSD identifiers / tight coordinate groups','109 / 109'],
           ['Conservative blocking groups','106'],['Li paths with complete source scalar features','104'],['Li metadata-recovery shortlist','93'],
           ['Strict external validation / exact BVSE pairs','0 / 0'],['Verified source-matched cathode phases','0']],columns=['Audit quantity','Result'])
    report('Executive_Report','Independent DFT reference audit',f'''
**External model validation remains NO-GO under the recorded strict admission policy.** The archive is numerically complete and useful for reference recovery, but source-wide methods do not supply record-linked convergence histories or complete original edge-choice provenance. No new external accuracy score is claimed.

{table(summary)}

All154 original labels and1078 images are preserved. Reconstructed targets match the older derived forward/reverse columns;6 internal-minimum profiles remain. There are146 conditional records and8 quarantined input/orientation cases. Of104 Li scalar-input records,93 pass the limited source-orientation/possible-overlap screen and are prioritized for metadata recovery; they are not an admitted external test set.

The109 identifiers form106 conservative blocking groups only after approximate, species-aware coordinate matching. Every alias/path is retained. Eleven FP paths have possible LiTraj parent correspondence, with no exact-coordinate parent certificate. This is not evidence for a new independent cathode sample count.

Eight primary-literature family leads and109 identifier-specific searches are indexed. Exact experimental phase, SOC and specimen correspondence remains unresolved for all source materials. XGBoost/AIGINN states are preserved; no saved GP/RF inference states exist, and the permitted exact-overlap refit exception was not triggered.

Keep Li2MnSiO4/mp-559240 as the best-prepared minimum-reference development candidate among the compared local options, conditional on physical qualification. The separate25-group retrospective queue and33 proposed geometric edges support the next reference-data work. Fourteen ordered mobility requirements are specified. Accepted rates and mobility labels remain zero; the CP22C RVE and cross-scale linkage remain NO-GO.

Review [the executed notebook](Checkpoint22E_Review.ipynb), the nine detailed reports, and [execution/provenance](execution_summary.json). All new work is confined to this directory; no commit or push.
''')
    report('FPDeErr_Source_Qualification','Source qualification',f'''
The existing compressed and uncompressed archive bytes match the published SHA-256 values. All154 active keys are present, with1078 finite energy/force images; the separately documented excluded113548|10 record remains excluded rather than being invented or repaired. See [source verification](source_verification.json) and the [official checksum/schema documentation](https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md).

**Protocol clarification from the primary paper:** §§4.3–4.4 specify VASP/PAW/PBE,520eV,spin polarization,MP-style U where applicable,0.05eV Gaussian smearing and Gamma-centered meshes. DFT endpoints use fixed cells,electronic1e-6eV/ionic-energy1e-4eV criteria and1000 steps; DFT-NEB is explicitly assigned0.05eV/A and1000 steps. §4.7 separately assigns the FP endpoint relaxation0.002eV/A and500 steps. Thus the brief's warning against simply copying FP settings is appropriate, but the DFT-NEB values are independently supported, and0.002eV/A is not a documented DFT endpoint threshold. [Paper, pp.41 and45](https://arxiv.org/pdf/2609.05714v3).

The [protocol registry](source_protocol_registry.csv) distinguishes those source-wide facts from missing per-run evidence:actual k meshes,U/magnetic states,POTCAR/version hashes,optimizer/spring/tangent/climbing settings,ionic histories and NEB convergence logs. The raw metadata explicitly lacks those details. Finite final forces neither reconstruct ionic-energy convergence nor prove a projected NEB residual. They are recorded, not used to impose the FP endpoint force threshold on DFT.

The source endpoints, finalized target DFT images and DFT-on-FP diagnostics remain separate. Only full_fp_neb_input feeds the conditional descriptor generator. No second archive or additional scientific dataset was downloaded. [Public schema and branch definitions](https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/README.md).

Record decisions are in [pathway_admission_registry.csv](pathway_admission_registry.csv). Conditional status is a conservative CP22E policy for a qualified reference benchmark, not a finding that the published energies are invalid. A future explicitly conditional stress-test policy would need separate review.
''')
    equations=r'''
\[
E_{\mathrm{range}}=\max_iE_i-\min_iE_i,\qquad
E_{0\to6}^{\ddagger}=\max_iE_i-E_0,\qquad
E_{6\to0}^{\ddagger}=\max_iE_i-E_6,
\]
\[
\Delta E=E_6-E_0=E_{0\to6}^{\ddagger}-E_{6\to0}^{\ddagger}.
\]
'''
    report('Target_Ontology_and_Reconstruction','Target ontology and reconstruction',f'''
{equations}

All154 seven-image arrays were recomputed at native floating precision; CSV serialization uses17 significant digits. The maximum absolute difference from the earlier derived forward/reverse/endpoint-delta tables is{float(t.filter(like='difference_eV').abs().max().max()):.3g}eV. The raw JSON contains no independent per-path stored scalar barrier label; agreement with the older CSV is a reconstruction regression check, not independent validation of an original spreadsheet scalar.

Six profiles have internal minima. None has an endpoint-adjacent descent under the explicitly recorded1e-8eV comparison, and all have an interior image above both endpoints. No profile is removed. An internal minimum can make profile range larger than either directional barrier. See [full reconstruction](DFT_target_reconstruction.csv) and [Figure2](figures/CP22E_02_targets.png).

The source paper's forward/backward terminology references lower/higher endpoint energies, whereas the fixed-orientation columns here reference image0/image6. The energy-ranked convention is kept in separate columns. Do not equate those names or overwrite the original literature Em target, whose direction/KRA convention is unresolved.

LiTraj Task B remains a max-minus-min DFT profile-range problem. These are sampled static energies, not transition-state free energies, diffusion coefficients or ionic conductivity. The highest sampled image is not a rigorously qualified saddle.

Source target coverage is narrow:Li ranges from0.008863 to1.048552eV and Na from0.009774 to1.228085eV;neither population contains a profile range at or above2eV. Even a future admitted cohort cannot assess the existing>=2eV high-barrier stress tail. Descriptive counts,independent blocking groups,means,medians and sample SDs are in [target coverage](target_coverage_by_ion.csv).
''')
    report('Cross_Source_Linkage','Cross-source structural linkage',f'''
All154 FP source paths were screened against867 exact LiTraj parents/1681 paths,619 original literature endpoint pairs and61 cathode identifiers. Additional parent/host checks use{link.get('original619_reconstructable_endpoint_union_parents','pending')} reconstructable literature endpoint-union parents; missing-mover/relaxed-host parents are not invented. Results are retained in [the crosswalk](exact_cross_source_matching.csv).

Full species-preserving StructureMatcher checks permit primitive/supercell/lattice transformations with scale=False. Tight tolerances are ltol=stol=1e-5 and0.001degrees; conservative blocking uses0.05/0.05/2degrees. These tolerances are explicit screening definitions, not experimental phase certificates. Formula agreement only selects coordinate comparisons.

No exact LiTraj parent overlap was certified. Eleven FP paths have possible parent/host overlap and remain unresolved;0 LiTraj groups were purged and0 refits performed. This does not prove every other FP record is globally independent:source parent/edge provenance and unknown original publication dependencies remain qualifications.

There are109 tight endpoint-union coordinate groups. Three approximate links reduce the conservative blocking count to106:ICSD127400/147920,27433/28381,and48649/48650. Their provenance IDs and distinct labels remain separate. The numerical106 agrees with the documented material count under this blocking definition;the authors' original equivalence rule is not recovered. Endpoint union is an overlap screen,not evidence of a synthesized pristine phase.

The55 within-source parent-pair records identify49 tight parent relations and6 approximate relations. A shared parent does not establish a common path. Independent endpoint fits can use different transformations;none is promoted to a common mover/site/image/orientation certificate or duplicate DFT label.

No exact FP–BVSE preconditioner pair is verified. The122421-row scalar source has no adequate FP endpoint/edge certificate. [BVSE audit](BVSE_external_pair_audit.csv) keeps Task C unavailable;no scalar is substituted by material/edge ID.
''')
    report('External_Validation_Report','External validation decision',f'''
**No qualified external evaluation was executed.** There are0 strictly admitted Li records,0 predictions and0 new fits. [External metrics](external_model_metrics.csv) deliberately leave MAE,RMSE,R2,bias,maximum group error and high-barrier errors unavailable. Empty [prediction output](external_inference_predictions.csv) has a defined schema;missing scores are not zeros.

There are104 complete source-only Li scalar rows;93 remain after direct-orientation and possible-overlap screening. Their record-level source/target provenance remains conditional under [the frozen admission policy](admission_protocol_v1.json). This is a promising recovery cohort,not a validated benchmark. All45 Na paths are kept separately;no Li-to-Na result is inferred.

Task B frozen scalar requirements are covered for104 paths:26 exported XGBoost scalars;27 original GP/RF scalar inputs including the constant Li-domain identity;3 physical scalars plus genuine frozen endpoint embeddings for Path_MLP. The embeddings were not generated before admission. [Feature coverage](model_feature_coverage.csv) and the per-path/per-feature [leakage audit](feature_availability_leakage_audit.csv) preserve missingness and input provenance. Initial-only composition/density descriptors are distinguished from endpoint/edge-dependent geometry.

The GP/RF recipe descriptions and internal predictions exist,but no fitted GP/RF inference-state artifact exists. Rebuilding them solely for export is outside the exact-overlap refit exception. XGBoost and AIGINN all-data fitted states and their checksums are present and unchanged. No surrogate family or alternative readout is substituted.

Existing CP22D internal Task B results are context only:

{table(internal_display)}

Those source-domain structure-group scores are not FP external measurements or paired comparisons with this checkpoint. No source/protocol sensitivity or per-structure external error distribution can be estimated with0 admitted predictions. The source itself contains0 profiles at or above2eV,so the existing high-barrier tail is not covered. All154 reference calculations belong to one benchmark publication;original per-phase publication dependencies remain unknown. FP-DeErr would additionally be a cross-protocol computational stress test against spin-polarized/U-corrected references,not experimental validation. Exact physical mobility and model generalization to the new source remain unestablished.
''')
    leads=csv('cathode_role_registry.csv');leadtable=leads[leads.literature_lead_DOI_or_URL.notna()][['icsd_id','family_context','literature_lead_DOI_or_URL']]
    report('Cathode_Role_Assessment','Cathode roles and experimental evidence',f'''
All109 ICSD identifiers and106 conservative groups have explicit role records. Identifier-specific publication discovery was attempted for every identifier;the28 query batches and source URLs are preserved in [the lookup registry](literature_lookup_registry.json). Search hits can be incidental number matches and are not automatically evidence. Eight relevant primary-literature family leads were reviewed;101 identifiers lack such a reviewed lead. Exact source-phase experimental linkage is unresolved for all109 IDs,so the verified cathode subset is empty.

{table(leadtable)}

The [role registry](cathode_role_registry.csv) distinguishes unknown exact-record roles from family-level cathode/electrolyte/conductor context. The local JSON supplies no per-material original crystallographic DOI or specimen bibliography.17 nominal source formulas do not exactly match the normalized endpoint-union composition;fractional occupancy and ordered defect representations need review rather than relabeling. Diagnostic symmetry is calculated at0.01A and does not independently certify a phase. See [phase diagnostics](material_phase_diagnostics.csv).

For example,Li6VCl8 has primary thermal-battery discharge evidence,which does not establish ambient rechargeable intercalation behavior;Li6CuB4O10 has reversible cathode-context evidence but polymorph and source ordering remain unresolved;the LiVOPO4 family has cathode evidence but the exact source ordered structure is not mapped. Lithium-containing electrolytes and anode studies are not promoted to cathodes. Each cited family paper and the evidence limit are recorded separately in the registry.

For all potential cathodes,the exact synthesis recipe/specimen,phase coordinates,SOC,vacancy and electronic state,temperature,and corresponding pathway are still required. No synthesis stability or operating performance is inferred from a formula,space-group label or low profile range. No FP record is automatically merged into Task A.
''')
    report('DFT_Acquisition_Priorities','Reference calculation priorities','''
The first data-recovery action is to resolve the93-path conditional Li shortlist:obtain record-linked endpoint/NEB convergence histories,DFT input provenance and original periodic edge choice;verify the possible parent relationships separately. This requests evidence for already archived calculations and does not launch new calculations or send messages.

The [25-group retrospective queue](retrospective_DFT_revalidation_queue.csv) combines existing CP21 revalidation information with CP22D held-out group errors and calibration diagnostics. It selects one path per coordinate group,orders by maximum existing-family group MAE and uses the original CP21 rank as a tie-break. Observed target errors belong only to this existing-label review queue. Large disagreement is a revalidation lead,not proof that a DFT label is wrong.

The [33-edge prospective queue](prospective_new_calculation_queue.csv) preserves the existing phase/orbit/clearance ordering. It uses no known outer-test error or target label. Missing target-free disagreement/uncertainty for genuinely new edges remains explicitly unavailable. Host-only clearance does not certify Li blocking,stable defects or a low barrier. Do not treat multiple new edges in one parent as new independent frameworks.

The existing stress diagnostics,group error tables,GP intervals and error-complementarity table were all consulted;their counts and reuse are recorded in diagnostic_reuse_summary.json. Calibration exchangeability is not established for FP-DeErr or for new candidate chemistries. Prefer genuinely new verified cathode parents and missing network orbits over extra similar paths in an already well-covered parent.

Li2MnSiO4/mp-559240 retains first position as a preparation candidate,not a predicted optimum. A new barrier reference should have its own versioned spin/SOC/defect protocol,compatible stable endpoints and directional labels. Preserve the old reference unchanged when revalidation differs;do not correct source labels using model residuals.
''')
    mobility_math=r'''
\[
k_{ij}(T)=\frac{k_BT}{h}\exp[-(G^\ddagger_{ij}(T)-G_i(T))/(k_BT)],\qquad
\frac{k_{ij}}{k_{ji}}=\exp[-(G_j-G_i)/(k_BT)].
\]
\[
\mathbf D_\sigma=\lim_{t\to\infty}\frac{\left\langle
(\sum_a\Delta\mathbf r_a)(\sum_a\Delta\mathbf r_a)^T\right\rangle}{2Nt},\qquad
\boldsymbol\mu=\frac{|q|\mathbf D_\sigma}{k_BT},\qquad
\boldsymbol\sigma=\frac{nq^2\mathbf D_\sigma}{k_BT}.
\]
'''
    report('Ionic_Mobility_Readiness','Minimum physical mobility reference',f'''
**Retain Pmn21 Li2MnSiO4/mp-559240 for minimum-reference preparation,with0 accepted physical rates.** The [candidate comparison](mobility_candidate_comparison.csv) also considers experimentally reconstructed LiFePO4 and the I-43m Li3NbS4 alternative. LiFePO4 is practically relevant but has unresolved source-cell/SOC correspondence;the matched Li3NbS4 parent lacks a matching barrier path. Neither currently offers a more complete locally qualified rate network.

The CP22B audit provides a127atom Li31Mn16Si16O64 source reference,31 modeled Li and32 ideal vacancy positions in a2x2x1 parent supercell. Nominal vacancy fraction1/32 is not verified experimental SOC. At4.5A,there are320 proposed directed events in6 geometric undirected orbits;2 orbits have source references and4 do not. The exact-reference graph has winding rank0. All source endpoint basins,free energies and rates still fail physical qualification. The2 archived references are initializers,not accepted saddles.

{mobility_math}

Here N is the explicitly modeled ion count and n=N/V uses the same carrier convention. Collective charge diffusion includes correlations and differs from tracer diffusion and chemical diffusion. The TST free-energy expression assumes a consistent saddle partition convention;alternatively reuse CP18 classical Vineyard products with matching energetic conventions,without double counting vibration factors. Explicit basin degeneracies must enter the detailed-balance convention consistently.

The [14-step calculation queue](minimum_mobility_calculation_queue.csv) specifies inputs,outputs,dependencies and acceptance criteria for phase/SOC/charge compensation,magnetic/electronic state,defect cells,stable endpoints,missing orbits,directional NEB,modes,prefactors,balance,network closure,rates,KMC,collective diffusion and conversion. Proposed0.01eV/A endpoint force and0.02eV energetic sensitivities are future acceptance proposals,not values reported for existing calculations. The old source endpoint forces around0.0756–0.0971eV/A are not promoted to stable-basin proof.

Reuse the existing src/transport CP17–18 TST,periodic geometry,configuration network,KMC clock/corrector and quantity-conversion modules. New code only audits their interfaces/tests;no physical rates,guessed10^13/s prefactors,DFT,MD or real-material KMC is generated. The old conditional full-Hessian plan remains10668 displaced-force evaluations,with3048 for one IS-plus-TS two-size reference;these exclude relaxation and NEB cost and assume later-verified reuse. Hardware time is unknown.
''')
    report('Microstructure_Linkage_Readiness','Microstructure linkage readiness','''
**NO-GO for atomic-to-electrode data fusion.** Preserve CP22A–22C and the failed CP22C RVE qualification. NLR NMC5321-UNCAL,unmatched NMC811 geometries,LiTraj,FP-DeErr and the Li2MnSiO4 mobility pilot are separate evidence populations.

The NLR252-cubed image has100.296micrometre extent at0.398micrometre resolution and a160micrometre coating context. Its eight spatial blocks belong to one specimen. Numerical solution acceptance did not establish RVE status:9/24 size comparisons,3/3 spatial comparisons and24/24 CBD sensitivities failed the recorded gates. Boundary-condition checks passed24/24. No whole-volume solve or new RVE claim is introduced.

Future linkage needs verified composition/polymorph,specimen/batch,SOC/defect population,temperature,carrier/transport quantity,particle orientation and scale,and uncertainty. Ionic pore tortuosity is not solid-cathode collective diffusion. Match the transport tensor and boundary regime before homogenization;independently measure/qualify electrolyte,CBD,electronic and solid-state contributions.

The [linkage registry](microstructure_linkage_readiness_registry.csv) lists the missing joins. There are0 matched atomic-particle-electrode transport tuples,0 new microstructure ML labels,and no use of the eight blocks as independent training samples. No PFM solver,artificial geometry or unmatched feature fusion was created.
''')
    decisions=pd.DataFrame(list(q['decisions'].items()),columns=['Workstream','Decision'])
    report('Go_NoGo_Decision','Decisions and remaining work',f'''
{table(decisions)}

This checkpoint completes the bounded integrity/requalification audit and returns a negative strict-admission result. It does not complete an external accuracy study. Required accuracy,per-structure error and protocol-sensitivity measurements remain unavailable;the GP/RF export gap also remains. All source IDs and provisional/failed records are retained with reasons.

Next review should choose a tightly scoped reference-recovery checkpoint:resolve original DFT run and endpoint/edge provenance for the93-path shortlist;adjudicate11 possible parent overlaps;recover original experimental phase bibliographies;and define any separately authorized conditional stress-test policy. If exact overlapping parents are later verified,purge entire LiTraj equivalence groups before a fixed-recipe refit. Do not tune on the new references.

For design relevance,first qualify the mp-559240 finite-defect electronic protocol and stable endpoints,then refine one directional path plus a compatible minimum/saddle vibrational reference. Expand to a rate-complete network only after that pilot passes. This is a preparation recommendation,not a material-selection optimum.

All10 reports,CSV audits,three figures,reproducible scripts and the executed notebook are confined to22E. Final tests,hash verification and measured elapsed time are in execution_summary.json. No previous checkpoint,original label or model state is changed;no commit or push. **Stop for user review.**
''')
    source_refs=[dict(reference_id='FPDeErr_publication',URL='https://arxiv.org/pdf/2609.05714v3',use='DFT protocol and target convention;source-wide evidence'),
      dict(reference_id='FPDeErr_schema',URL='https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md',use='published checksums and serialized branch definitions'),
      dict(reference_id='FPDeErr_component',URL='https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/README.md',use='workflow and independent endpoint/MIC convention'),
      dict(reference_id='FPDeErr_data',URL='https://doi.org/10.6084/m9.figshare.33332610',use='existing local DFT energies/forces/structures;not redownloaded')]
    for identifier,(_,context,url,limit) in __import__('qualify_and_prioritize').LITERATURE_LEADS.items():
        source_refs.append(dict(reference_id='family_lead_ICSD_'+identifier,URL=url,use=context+'; '+limit))
    pd.DataFrame(source_refs).to_csv(OUT/'reference_registry.csv',index=False)
    make_notebook(equations,mobility_math)

def make_notebook(equations,mobility_math):
    md=nbformat.v4.new_markdown_cell;code=nbformat.v4.new_code_cell
    cells=[md('# Checkpoint22E: independent DFT reference and mobility readiness\n\n**Strict external validation: NO-GO.** This review documents the new source checks,conditional inputs,unresolved phase roles and next calculation requirements. All CP17–22D outputs remain unchanged. No new fits or physical simulations.\n\nThe FP-DeErr energies come from the existing [DFT archive](https://doi.org/10.6084/m9.figshare.33332610).'),
      code("from pathlib import Path\nimport json, sys\nimport pandas as pd\nfrom IPython.display import display, Image\nHERE=Path.cwd()\nassert (HERE/'qualification_summary.json').exists()\nq=json.loads((HERE/'qualification_summary.json').read_text())\nprint('Kernel:',sys.executable)\ndisplay(pd.DataFrame({k:[v] for k,v in q.items() if k in ['paths','Li','Na','source_ICSD_identifiers','conservative_parent_blocking_groups','strict_external_Li_paths','conditional_Li_scalar_paths']}))"),
      md('## Source verification and protocol\n\nCompressed/uncompressed hashes and all1078 images were verified. The primary paper resolves the DFT/FP protocol ambiguity;the precise values and evidence levels are in the [source qualification report](Checkpoint22E_FPDeErr_Source_Qualification.md) and protocol registry. Source-wide methodology does not supply each run\'s convergence history.\n\nChanges:added an integrity audit and new reconstruction columns;preserved both older derived CSVs and all original source bytes.'),
      code("s=json.loads((HERE/'source_verification.json').read_text())\nprint('Published hash verified:',s['published_checksum_verified'],'; complete images:',s['complete_images'])\ndisplay(pd.read_csv(HERE/'source_protocol_registry.csv')[['branch','parameter','value','evidence_scope']])"),
      code("display(Image(filename=str(HERE/'figures/CP22E_01_admission.png')))\nprint((HERE/'figures/CP22E_01_admission_caption.md').read_text())"),
      md('## Target reconstruction\n'+equations+'\nAll original floating precision is retained. Range,directional barriers and endpoint difference are separate labels. Source energy-ranked forward/backward names also remain separate. Six internal minima are retained. No static profile is called a transition-state free energy or conductivity measurement.'),
      code("targets=pd.read_csv(HERE/'DFT_target_reconstruction.csv')\nprint('Internal minima:',int(targets.internal_minimum.sum()))\ndisplay(targets[['pathway_key','profile_range_eV','forward_from_image0_eV','reverse_from_image6_eV','endpoint_delta_eV','internal_minimum']].head(8))\ncoverage=pd.read_csv(HERE/'target_coverage_by_ion.csv')\ndisplay(coverage[['mobile_ion','n_paths','minimum_profile_range_eV','median_profile_range_eV','maximum_profile_range_eV','n_profile_range_ge2_eV']])\nprint('No source profile reaches2eV;high-barrier external stress performance cannot be measured.')\ndisplay(Image(filename=str(HERE/'figures/CP22E_02_targets.png')))\nprint((HERE/'figures/CP22E_02_targets_caption.md').read_text())"),
      md('## Coordinate overlap and features\n\n109 ICSD identifiers form109 tight groups and106 conservative blocking groups. All IDs and labels remain separate. Full-species coordinate/lattice checks screen possible LiTraj,original619 and cathode61 relationships;formula similarity never establishes a path. Eleven possible LiTraj overlaps remain unresolved.\n\n104 Li paths have complete scalar inputs generated only from the unrelaxed source branch. Source-MIC winding agrees numerically with the reference for148 unambiguous cases,but original DFT edge-choice provenance and per-run convergence remain incomplete. Eight composition/density scalars can use an initial structure;local geometry needs an identified mover and appropriate endpoints/edge. Target structures are used only for integrity diagnostics.'),
      code("link=json.loads((HERE/'linkage_summary.json').read_text())\ndisplay(pd.DataFrame([{k:v for k,v in link.items() if k!='matching_tolerances'}]))\ndisplay(pd.read_csv(HERE/'model_feature_coverage.csv'))\ndisplay(Image(filename=str(HERE/'figures/CP22E_03_path_coverage.png')))\nprint((HERE/'figures/CP22E_03_path_coverage_caption.md').read_text())"),
      md('## External model evaluation\n\nNo strict cohort is admitted,so no external predictions or accuracy estimates are produced. The93-path limited-screening list is a metadata-recovery population. Na45 remains separate and Task C has no exact independent BVSE pairs. Saved XGBoost/AIGINN states are frozen;GP/RF fitted-state export is absent and no permitted exact-overlap refit was triggered. These unavailable results must not be presented as zero error.'),
      code("display(pd.read_csv(HERE/'external_model_metrics.csv'))\nprint('External prediction rows:',len(pd.read_csv(HERE/'external_inference_predictions.csv')))\nprint('Existing internal-domain scores, not external results:')\ndisplay(pd.read_csv(HERE/'internal_validation_context.csv'))"),
      md('## Cathode roles and synthesis evidence\n\nEvery source identifier has a role row and a bibliographic lookup. Eight primary-literature family leads were reviewed,with no exact phase/SOC/specimen certificate. 17 nominal source compositions differ from their ordered endpoint-union representation. Classifications stay unknown at the exact-record level;thermal-battery cathode,anode and electrolyte family evidence does not automatically qualify a rechargeable cathode path. See [role assessment](Checkpoint22E_Cathode_Role_Assessment.md).'),
      code("roles=pd.read_csv(HERE/'cathode_role_registry.csv')\nprint('Role rows:',len(roles),'verified exact cathode phases:',int(roles.verified_cathode_subset_eligible.sum()))\ndisplay(roles[roles.literature_lead_DOI_or_URL.notna()][['icsd_id','source_formula','family_context','literature_lead_DOI_or_URL']])"),
      md('## Physical mobility and separate acquisition queues\n'+mobility_math+'\nThe31 modeled Li and1/32 nominal vacancy reference are an explicitly planned finite-defect scenario,not established experimental SOC. Retain mp-559240 for preparation based on its existing phase and network evidence. No accepted physical rates exist;the complete14-step queue uses the unchanged CP17–18 TST/KMC and quantity-conversion infrastructure.\n\nThe25-group retrospective queue may use observed errors. The33-edge prospective queue uses phase/orbit/geometry evidence and contains no known target errors. New-edge uncertainty and rates remain unavailable.'),
      code("display(pd.read_csv(HERE/'mobility_candidate_comparison.csv')[['candidate_id','recommendation','accepted_physical_rates']])\nqueue=pd.read_csv(HERE/'minimum_mobility_calculation_queue.csv')\ndisplay(queue[['priority','quantity','status']])\ndisplay(pd.read_csv(HERE/'retrospective_DFT_revalidation_queue.csv')[['CP22E_revalidation_rank','material_id','structure_equivalence_group','maximum_existing_family_group_MAE_eV']].head(5))\ndisplay(pd.read_csv(HERE/'prospective_new_calculation_queue.csv')[['CP21_geometric_rank','candidate_id','parent_phase_cathode_verified','uses_known_outer_test_error']].head(5))"),
      md('## Multiscale boundary and complete change record\n\nThe NLR NMC532 RVE remains NO-GO. Its eight blocks remain one specimen;unmatched NMC811,LiTraj,FP-DeErr and the Li2MnSiO4 reference are not fused. Exact material/phase/specimen/SOC/temperature/quantity evidence is required.\n\nNew22E files comprise source/target/image audits,coordinate crosswalks,tight/conservative groups,conditional endpoint features and leakage registry,154 admission decisions,109 material role rows and106 group summaries,explicitly empty external prediction outputs,25 retrospective and33 prospective priorities,14 mobility requirements,three UIUC figures,ten reports,tests and provenance manifests. No historical file or label was cleared. No datasets were downloaded,no model was fitted,no physical simulation was run,and no commit/push was made.\n\n[Executive report](Checkpoint22E_Executive_Report.md) · [Source qualification](Checkpoint22E_FPDeErr_Source_Qualification.md) · [Targets](Checkpoint22E_Target_Ontology_and_Reconstruction.md) · [Cross-source linkage](Checkpoint22E_Cross_Source_Linkage.md) · [External evaluation](Checkpoint22E_External_Validation_Report.md) · [Roles](Checkpoint22E_Cathode_Role_Assessment.md) · [Priorities](Checkpoint22E_DFT_Acquisition_Priorities.md) · [Mobility](Checkpoint22E_Ionic_Mobility_Readiness.md) · [Microstructure](Checkpoint22E_Microstructure_Linkage_Readiness.md) · [Decision](Checkpoint22E_Go_NoGo_Decision.md).\n\n**Stop for review.**')]
    for cell in cells:
        if cell.cell_type=='markdown':cell.source=polish(cell.source)
    nb=nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}})
    path=OUT/'Checkpoint22E_Review.ipynb';nbformat.write(nb,path)
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    # IPC avoids opening TCP ports in a restricted workspace. A relative
    # socket prefix also stays below macOS's Unix-socket path-length limit.
    (OUT/'runtime').mkdir(exist_ok=True)
    os.chdir(OUT)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,
                     ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',IPYTHONDIR=str(OUT/'runtime/ipython'),
      JUPYTER_RUNTIME_DIR=str(OUT/'runtime/jupyter'),MPLCONFIGDIR=str(OUT/'runtime/matplotlib'))
    client=NotebookClient(nb,km=km,timeout=120,resources={'metadata':{'path':str(OUT)}})
    try:
        client.execute(env=env);nbformat.write(nb,path)
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
    errors=[output for cell in nb.cells if cell.cell_type=='code' for output in cell.get('outputs',[]) if output.output_type=='error']
    assert not errors,errors
    dump('notebook_execution.json',dict(code_cells=sum(c.cell_type=='code' for c in nb.cells),
          executed_code_cells=sum(c.cell_type=='code' and c.execution_count is not None for c in nb.cells),
          embedded_figures=sum('image/png' in output.get('data',{}) for c in nb.cells for output in c.get('outputs',[])),
          errors=0,kernel_python=sys.executable))

if __name__=='__main__':main()
