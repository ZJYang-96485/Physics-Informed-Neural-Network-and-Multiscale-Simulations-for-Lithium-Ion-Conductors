"""Checkpoint 17 reproducible data audit, synthetic benchmarks and notebook builder.

Usage: .venv/bin/python results/ml/checkpoint17_build.py --archive /tmp/checkpoint17_nebDFT2k.zip
The archive is original LiTraj nebDFT2k; no values from other fidelities are joined.
"""
import argparse, hashlib, io, json, platform, re, subprocess, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import nbformat
from ase.io import read
from ase.geometry import find_mic
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
R=ROOT/'results/ml'; REF=ROOT/'references'; F=R/'figures/checkpoint17'
from src.transport.feature_engineering import structure_features,FEATURES
from src.transport.dft_provenance import target_gate
from src.transport.transition_state_theory import rate,KB_EV
from src.transport.migration_network import Network,Edge
from src.transport.kmc import simulate,initialize_occupancy,block_diffusion
from src.transport.mobility_physics import isotropic,mobility_tensor_cm2_Vs,haven_ratio

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def csv(name,rows,columns=None):
    frame=rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows,columns=columns)
    frame.to_csv(R/f'checkpoint17_{name}.csv',index=False); return frame

def freeze_inputs():
    tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
    return {p:sha(ROOT/p) for p in tracked if p and (ROOT/p).is_file() and not p.startswith(('src/','tests/','references/')) and 'checkpoint17' not in p and 'Ionic_Mobility_XGBoost' not in p and 'Day15_' not in p}

def archive_audit(archive):
    z=zipfile.ZipFile(archive); index=pd.read_csv(z.open('nebDFT2k/nebDFT2k_index.csv'))
    assert len(index)==1681 and index.material_id.nunique()==867 and index.edge_id.is_unique
    paths=[]; structures=[]; features=[]; seen={}
    for n,row in enumerate(index.itertuples(index=False)):
        member='nebDFT2k/'+row.edge_id+'_relaxed.xyz'; payload=z.read(member)
        frames=read(io.StringIO(payload.decode()),index=':',format='extxyz')
        a,b=frames[0],frames[-1]; symbols=a.get_chemical_symbols()
        species_ok=all(x.get_chemical_symbols()==symbols for x in frames)
        finite=all(np.isfinite(x.positions).all() and x.pbc.all() for x in frames)
        energies=np.array([x.get_potential_energy() for x in frames]); barrier=energies.max()-min(energies[0],energies[-1])
        vectors,distances=find_mic(b.positions-a.positions,a.cell,a.pbc)
        li=np.where(np.array(symbols)=='Li')[0]; mover=int(li[np.argmax(distances[li])])
        digest=hashlib.sha256(np.round(np.r_[a.cell.array.ravel(),a.positions.ravel()],8).tobytes()+','.join(symbols).encode()).hexdigest()
        initial_member='nebDFT2k/'+row.edge_id+'_init.xyz'
        paths.append(dict(source='LiTraj nebDFT2k',citekey='Dembitskiy2025',material_id=row.material_id,edge_id=row.edge_id,
            exact_structure_id='sha256:'+digest,initial_structure_sha256=digest,trajectory_sha256=hashlib.sha256(payload).hexdigest(),
            archive_member=member,initial_path_member=initial_member,initial_path_available=initial_member in z.namelist(),
            dft_protocol_id='LiTraj_PBE_nonspin_520_Gamma_v1',fidelity='DFT',n_images=len(frames),atom_count=len(a),
            species_order_verified=species_ok,all_images_finite_periodic=finite,mobile_ion='Li',mover_index_zero_based=mover,
            hop_length_A=distances[mover],initial_energy_eV=energies[0],final_energy_eV=energies[-1],highest_image_energy_eV=energies.max(),
            indexed_barrier_eV=row.em_dft,reconstructed_lower_endpoint_barrier_eV=barrier,barrier_difference_eV=barrier-row.em_dft,
            discrete_image_barrier_matches_index=bool(abs(barrier-row.em_dft)<1e-5),
            energy_correspondence_status='matches discrete image barrier' if abs(barrier-row.em_dft)<1e-5 else 'index exceeds discrete maximum; inspect interpolation and source energy convention before rate use',
            parent_site_endpoint_encoding=row.edge_id.split('_',1)[1],phase_cathode_verified=False,finite_SOC_defined=False,
            complete_network_verified=False,phonon_prefactor_available=False,
            target_eligibility='isolated DFT hop only; collective mobility unavailable'))
        if row.material_id not in seen:
            seen[row.material_id]=digest
            out=structure_features(a)
            features.append(dict(material_id=row.material_id,representative_edge_id=row.edge_id,
                exact_structure_id='sha256:'+digest,protocol_id='LiTraj_PBE_nonspin_520_Gamma_v1',fidelity='DFT',
                formula=a.get_chemical_formula(),**out))
            structures.append(dict(material_id=row.material_id,representative_edge_id=row.edge_id,
                exact_structure_id='sha256:'+digest,source_member=member,image_index=0,formula=a.get_chemical_formula(),
                structure_provenance='DFT-relaxed vacancy endpoint, NOT unrelaxed centroid/BVSE input',
                parent_structure_provenance='MP input ID; relaxed vacancy configuration differs from stoichiometric MP parent',
                species_order_verified=species_ok,phase_verified=False,cathode_role_verified=False,
                structural_family='pending_structure_match_'+row.material_id,
                family_status='MP identifier placeholder; independent structural family not yet certified',
                protocol_id='LiTraj_PBE_nonspin_520_Gamma_v1'))
        if n%300==0: print('LiTraj audited',n+1,'/',len(index),flush=True)
    p=csv('dft_path_crosswalk',paths); s=csv('dft_structure_crosswalk',structures)
    csv('dft_structure_features_candidates',features)
    csv('attempt_frequency_audit',[dict(material_id=r.material_id,edge_id=r.edge_id,frequencies_available=False,
        initial_state_frequencies='',saddle_state_frequencies='',frequency_units='not supplied',imaginary_mode_frequency=np.nan,
        imaginary_mode_verified=False,prefactor_s=np.nan,frequency_convergence='unavailable',supercell_convergence='unavailable',
        dft_protocol_id=r.dft_protocol_id,status='missing phonon calculations; constant prefactor proxy only') for r in p.itertuples()])
    counts=p.groupby('material_id').size()
    csv('migration_network_registry',[dict(material_id=m,observed_DFT_paths=int(counts[m]),
        geometric_parent_sites_available='requires parent-cell reconstruction',symmetry_expansion_verified=False,
        all_required_edges_calculated=False,occupancy_configuration_verified=False,network_complete=False,
        dimensionality=np.nan,percolation_status='not evaluated from incomplete DFT subsample',
        primary_mobility_eligible=False) for m in counts.index])
    csv('missing_calculation_manifest',[dict(material_id=m,protocol_id='LiTraj_PBE_nonspin_520_Gamma_v1',
        priority=1,required_calculations='exact cathode phase and lithiation endpoints; parent site mapping; symmetry-complete connected edge set; endpoint energies on common reference; each configuration barrier; stable/saddle Hessians; phonon and force convergence; vacancy/SOC series; KMC block/time/size/seed convergence',
        completion_status='not performed',reason='random DFT path subsampling cannot establish complete network') for m in counts.index])
    return index,p,s

def protocols():
    common=dict(xc='PBE',hubbard_u='none',pseudopotential='VASP PAW recommended; Li 1 valence; exact release pending',cutoff_eV=520,
        kpoint_mesh='Gamma only',magnetic_configuration='non-spin-polarized',supercell='all directions >8 angstrom; per-path lattice in xyz',
        relaxation_convergence='FIRE max force <0.1 eV/angstrom',neb_settings='CI-NEB improved tangent; 3-5 intermediates; BVSE initial guess',
        phonon_settings='not provided',force_convergence='0.1 eV/angstrom',calculation_version='VASP exact version not reported in distributed archive',
        source_doi='10.1038/s41524-025-01571-z',evidence='paper Methods DFT calculations and NEB pp.8-9; protocol discussion p.4',
        source_alignment='reported PBE coordinate-relaxation method consistent; fixed input lattice inherited from MP, cell-relaxation alignment unverified; incomplete per-run metadata and no Hessians')
    csv('dft_protocol_registry',[dict(protocol_id='LiTraj_PBE_nonspin_520_Gamma_v1',fidelity='DFT',**common),
        dict(protocol_id='Devi_literature_separate',fidelity='DFT',xc='GGA/GGA+U heterogeneous',source_doi='10.1038/s41597-025-06196-x',source_alignment='not eligible for primary homogeneous mobility cohort'),
        dict(protocol_id='UMA_separate',fidelity='MLIP',source_doi='10.6084/m9.figshare.32221506.v1',source_alignment='auxiliary only'),
        dict(protocol_id='CHGNet_separate',fidelity='MLIP',source_doi='10.57760/sciencedb.j00113.00321',source_alignment='auxiliary only')])

def ontology_and_empty_outputs():
    csv('target_ontology',[
        dict(quantity='D_star',definition='single-ion tracer MSD / (2Nt) tensor',units='cm2/s',role='secondary',citekey='Carvalho2022'),
        dict(quantity='D_sigma',definition='total ion displacement outer product / (2Nt) tensor',units='cm2/s',role='primary intermediate',citekey='VanDerVen2001'),
        dict(quantity='D_chem',definition='chemical diffusion under concentration gradient; includes thermodynamic factor',units='cm2/s',role='external only',citekey='VanDerVen2020'),
        dict(quantity='D_J',definition='uncorrelated jump-rate displacement sum /2',units='cm2/s',role='proxy only',citekey='VanDerVen2001'),
        dict(quantity='mu_charge',definition='abs(q) D_sigma/(kB T); isotropic trace/3',units='cm2/(V s)',role='primary log10 target',citekey='Carvalho2022'),
        dict(quantity='sigma_ion',definition='n abs(q) mu_charge',units='S/cm',role='derived with explicit carrier density',citekey='Carvalho2022'),
        dict(quantity='Haven_ratio',definition='D_star / D_sigma',units='dimensionless',role='correlation diagnostic',citekey='Carvalho2022')])
    columns=['observation_id','material_id','exact_structure_id','structural_family','protocol_id','fidelity','mobile_ion',
        'temperature_K','soc','vacancy_fraction','log10_mu_charge_cm2_Vs','log10_D_charge_collective_cm2_s',
        'network_complete','attempt_frequency_verified','kmc_converged','phase_verified',
        'structural_family_verified','protocol_verified','detailed_balance_verified','physical_tests_passed']
    columns += [f'{quantity}_{i}{j}' for quantity in ['D_charge_m2_s','D_tracer_m2_s','mu_charge_cm2_Vs'] for i in 'xyz' for j in 'xyz']
    columns += ['Haven_ratio','mobility_anisotropy','principal_mu_1_cm2_Vs','principal_mu_2_cm2_Vs','principal_mu_3_cm2_Vs','log10_mu_standard_error']
    labels=csv('kmc_mobility_labels',[],columns)
    csv('dft_mobility_feature_dataset',[],columns+[f for f in FEATURES if f not in columns])
    csv('model_metrics',[],['protocol','model','mae_log10','rmse_log10','r2','spearman','group_balanced_mae','mae_physical_cm2_Vs','factor_of_error'])
    csv('oof_predictions',[],['protocol','fold','model','observation_id','structural_family','actual','predicted'])
    csv('feature_importance',[],['protocol','fold','feature','gain','permutation_mae'])
    rows=[]
    definitions={
        'mobile_ion_Na':('Indicator: Na=1, Li=0','dimensionless'),
        'mobile_fraction':('Occupied Li/Na atom count divided by total atoms in the distributed vacancy cell','dimensionless'),
        'volume_per_atom_A3':('Periodic cell volume divided by total atom count','angstrom^3/atom'),
        'mass_density_g_cm3':('Sum of ASE standard atomic masses divided by cell volume','g/cm^3'),
        'lattice_length_anisotropy':('Longest divided by shortest cell-vector norm; basis dependent','dimensionless'),
        'mean_mobile_anion_min_A':('Mean over occupied mobile sites of nearest recognized-anion MIC distance; robust ASE triclinic MIC','angstrom'),
        'mean_mobile_anion_count_3A':('Mean count of periodic anion images within 3 angstrom of each occupied mobile site','count'),
        'temperature_K':('User-specified operating temperature; never DFT-derived','K'),
        'soc':('User-defined fractional state of charge with phase-specific charged/discharged reference','dimensionless')}
    for f in FEATURES:
        definition,unit=definitions.get(f,('Cell-vector norm' if f.endswith('_A') else 'Angle between the named cell vectors','angstrom' if f.endswith('_A') else 'degree'))
        if f.startswith('host_fraction_'):
            definition='Atom count of '+f.replace('host_fraction_','')+' divided by all non-mobile-ion framework atoms; zero denotes absent element'
            unit='dimensionless'
        rows.append(dict(feature=f,block='operating conditions' if f in ['temperature_K','soc'] else 'DFT stable structure',
            input_provenance='user-defined operating condition' if f in ['temperature_K','soc'] else 'same-protocol equilibrium endpoint',
            availability='required at inference',predictor_eligible=True,
            physical_definition=definition,units=unit,target_information_used=False))
    for f in ['NEB_barrier','KRA','TS_energy','TS_coordination','Vineyard_prefactor','phonon_frequency','KMC_rate','KMC_diffusivity','KMC_mobility','source_id','paper_id','group_id']:
        rows.append(dict(feature=f,block='excluded',input_provenance='target generation or metadata',availability='prohibited',predictor_eligible=False,
            physical_definition='target input/output or identifier; excluded',target_information_used=True))
    for f in ['site_multiplicity','vacancy_fraction','geometric_network_dimensionality','Voronoi_volume','band_gap','Bader_charge']:
        rows.append(dict(feature=f,block='deferred',input_provenance='requires validated parent-site mapping or extra calculation',availability='not yet verified',predictor_eligible=False,
            physical_definition='candidate for future prespecified ablation; never imputed',target_information_used=False))
    csv('xgboost_feature_registry',rows)
    return labels

def benchmarks():
    rows=[]
    for side in [3,4]:
        edges=[Edge(0,0,tuple(sign*np.eye(3,dtype=int)[axis]),1.,'analytical synthetic random walk') for axis in range(3) for sign in [-1,1]]
        net=Network([[0,0,0]],np.eye(3),edges,'synthetic_cubic',True,'analytic_not_DFT').supercell((side,side,side))
        for events in [2000,8000]:
            for seed in range(8):
                tr=simulate(net,initialize_occupancy(len(net.fractional_sites),1,seed),events=events,equilibration_events=100,seed=seed)
                out=block_diffusion(tr,blocks=20); D=isotropic(out['D_charge_tensor_m2_s'])
                tensor_values={f'D_charge_{i}{j}_m2_s':float(out['D_charge_tensor_m2_s'][ii,jj]) for ii,i in enumerate('xyz') for jj,j in enumerate('xyz')}
                rows.append(dict(benchmark='synthetic_single_particle_cubic',not_material_label=True,seed=seed,events=events,supercell_side=side,
                    simulated_time_s=tr['times_s'][-1],block_duration_s=out['block_duration_s'],D_charge_iso_m2_s=D,
                    analytical_D_m2_s=1e-20,relative_error=(D-1e-20)/1e-20,
                    block_standard_error_m2_s=float(np.trace(out['charge_tensor_standard_error'])/3),
                    Haven_ratio=haven_ratio(isotropic(out['D_tracer_tensor_m2_s']),D),**tensor_values))
    audit=csv('kmc_convergence_audit',rows)
    proxy=[]
    # Rates are a sensitivity illustration only; no material/path mobility labels.
    for T in [250,300,400,500,600]:
        for nu in [1e12,1e13,1e14]:
            gamma=rate(.5,T,nu); proxy.append(dict(benchmark='synthetic_0p5eV_3A_isotropic_walk',temperature_K=T,
                assumed_prefactor_s=nu,barrier_eV=.5,jump_distance_A=3,total_jump_rate_s=gamma,
                D_jump_cm2_s=gamma*(3e-8)**2/6,proxy_mu_cm2_Vs=gamma*(3e-8)**2/6/(KB_EV*T),
                target_type='constant_prefactor_uncorrelated_jump_proxy',primary_training_eligible=False))
    return audit,csv('constant_prefactor_proxy',proxy)

def literature():
    rows=[]
    for T,mu,err in [(450,6.34e-4,.40e-4),(550,6.60e-4,.48e-4),(650,8.30e-4,.98e-4)]:
        rows.append(dict(material_formula='AgI',exact_phase='alpha',mobile_ion='Ag',soc=np.nan,temperature_K=T,
            reported_quantity='calculated drift mobility',value=mu,uncertainty=err,unit='cm2/(V s)',measurement_method='first-principles NEMD',
            carrier_concentration_cm3=np.nan,conversion_method='none; direct reported mobility',Haven_ratio=.29 if T==450 else np.nan,
            thermodynamic_factor=np.nan,original_doi='10.1038/s41598-022-21561-1',paper_location='Table 1; Table 2 for Haven ratio at 450 K',
            comparability='method/unit benchmark only; Ag superionic conductor, not cathode',training_external_status='external benchmark; never training'))
    # Existing GITT/EIS source is preserved as a measurement lead, no invented values.
    for p in sorted((ROOT/'data/raw/experimental_cathode_transport').glob('*.parquet')):
        rows.append(dict(material_formula='',exact_phase='unverified commercial electrode',mobile_ion='Li',reported_quantity='chemical diffusivity or impedance',
            value=np.nan,unit='requires original table review',original_doi='',
            source_dataset_doi='10.5281/zenodo.15537285' if 'GITT' in p.name else '10.5281/zenodo.15537281',
            measurement_method='GITT time/current/voltage record' if 'GITT' in p.name else 'EIS impedance spectrum',paper_location=str(p.relative_to(ROOT)),comparability='raw measurement lead; no transport coefficient or original-paper link accepted; thermodynamic factor and phase/SOC mapping required',
            training_external_status='review lead only; no numerical comparison accepted'))
    return csv('literature_validation',rows)

def figures(audit,proxy,index):
    F.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'cp17'})
    def save(fig,name):
        fig.tight_layout(rect=(0,.07,1,1) if name=='Figure_01_Synthetic_TST_Sensitivity' else (0,0,1,1))
        for ext in ['png','pdf','svg']:
            kwargs={'metadata':{'CreationDate':None,'ModDate':None}} if ext=='pdf' else ({'metadata':{'Date':None}} if ext=='svg' else {})
            fig.savefig(F/(name+'.'+ext),dpi=300,**kwargs)
        plt.close(fig)
    fig,ax=plt.subplots(figsize=(6.75,3.5))
    for color,(nu,g) in zip(['#13294B','#FF5F05','#6FA3CF'],proxy.groupby('assumed_prefactor_s')):
        ax.semilogy(g.temperature_K,g.proxy_mu_cm2_Vs,'o-',color=color,label=f'assumed prefactor {nu:.0e} s$^{{-1}}$')
    ax.set(xlabel='Temperature (K)',ylabel='Jump mobility proxy (cm² V$^{-1}$ s$^{-1}$)',title='Synthetic TST sensitivity: 0.5 eV barrier, 3 Å jumps')
    ax.legend(fontsize=8)
    fig.text(.5,.02,'Synthetic benchmark only; no material mobility labels',ha='center',fontsize=8)
    save(fig,'Figure_01_Synthetic_TST_Sensitivity')
    fig,ax=plt.subplots(figsize=(6.75,3.5))
    for side,color in [(3,'#13294B'),(4,'#FF5F05')]:
        g=audit[audit.supercell_side==side].groupby('events').D_charge_iso_m2_s.agg(['mean','std','count'])
        ax.errorbar(g.index,g['mean']/1e-20,yerr=g['std']/np.sqrt(g['count'])/1e-20,fmt='o-',color=color,label=f'{side}×{side}×{side}, one walker')
    ax.axhline(1,color='gray',linestyle='--',label='analytical D'); ax.set(xlabel='Production events',ylabel='D / analytical D',title='Synthetic KMC time and cell-size benchmark')
    ax.legend(fontsize=8); save(fig,'Figure_02_Synthetic_KMC_Convergence')
    fig,ax=plt.subplots(figsize=(6.75,3.5)); values=[1681,867,0,0]
    ax.bar(['DFT\npaths','MP\nmaterial IDs','Complete DFT\nrate networks','Collective\nmobility labels'],values,color=['#13294B','#1D58A7','#FF5F05','#FF5F05'])
    for i,v in enumerate(values): ax.text(i,v+25,str(v),ha='center')
    ax.set(ylabel='Count',title='LiTraj DFT coverage and collective-mobility readiness',ylim=(0,1900))
    ax.text(.97,.95,'Source: Dembitskiy2025; complete nebDFT2k archive',ha='right',transform=ax.transAxes,fontsize=7)
    save(fig,'Figure_03_DFT_Target_Readiness')
    candidates=pd.read_csv(R/'checkpoint17_dft_structure_features_candidates.csv')
    columns=['mobile_fraction','volume_per_atom_A3','mass_density_g_cm3','lattice_length_anisotropy','mean_mobile_anion_min_A','mean_mobile_anion_count_3A']
    labels=['Mobile fraction','Volume / atom','Mass density','Cell anisotropy','Nearest anion','Anion count 3 Å']
    matrix=candidates[columns].corr(method='spearman').to_numpy()
    fig,ax=plt.subplots(figsize=(6.75,4.5)); im=ax.imshow(matrix,vmin=-1,vmax=1,cmap='coolwarm')
    ax.set_xticks(range(6),labels,rotation=35,ha='right'); ax.set_yticks(range(6),labels)
    for i in range(6):
        for j in range(6): ax.text(j,i,f'{matrix[i,j]:.2f}',ha='center',va='center',color='white' if abs(matrix[i,j])>.7 else 'black',fontsize=8)
    fig.colorbar(im,ax=ax,label='Spearman correlation',shrink=.8)
    ax.set_title('Candidate DFT endpoint descriptors: 867 representative MP IDs')
    save(fig,'Figure_04_Candidate_Structural_Correlations')

def readiness():
    rows=[('homogeneous_DFT_protocol','conditional','Reported PBE/nonspin/520 eV/Gamma; exact PAW/version and convergence studies incomplete'),
      ('exact_endpoint_structures','pass','All 1681 trajectories parsed; 867 MP IDs, not certified families'),
      ('verified_cathode_phases','blocked','Cathode role, parent-phase matching, SOC reference not certified'),
      ('complete_migration_networks','blocked','DFT edges randomly subsampled; no demonstrated symmetry-complete rate graph'),
      ('attempt_frequencies','blocked','No stable/saddle phonon spectra or Vineyard rates'),
      ('detailed_balance','blocked_for_materials','Analytical module tested; no complete material free-energy/rate network'),
      ('finite_SOC_configurations','blocked','One vacancy endpoint is not a controlled finite-SOC configuration ensemble'),
      ('collective_mobility_targets','blocked','Zero accepted labels; no DFT-network KMC performed'),
      ('pretarget_features','conditional','Representative stable DFT endpoint geometry available; complete site/network/SOC features pending'),
      ('independent_labeled_families','blocked','Zero labeled families; 867 MP IDs cannot be counted as mobility training examples'),
      ('model_comparison','blocked','Executable median/Ridge/XGBoost functions; no valid target for training'),
      ('external_mobility_validation','blocked','Ag benchmark is method-only; GITT is chemical diffusion, not charge mobility'),
      ('reference_coverage','conditional','All extracted references indexed; unresolved metadata/claims explicitly pending')]
    return csv('model_readiness_audit',[dict(gate=g,status=s,evidence=e) for g,s,e in rows])

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--archive',type=Path,required=True); ap.add_argument('--reuse-data',action='store_true'); args=ap.parse_args()
    before=freeze_inputs(); print('Frozen historical files:',len(before),flush=True)
    if not args.reuse_data: index,paths,structures=archive_audit(args.archive)
    else:
        index=pd.read_csv(zipfile.ZipFile(args.archive).open('nebDFT2k/nebDFT2k_index.csv'))
        paths=pd.read_csv(R/'checkpoint17_dft_path_crosswalk.csv'); structures=pd.read_csv(R/'checkpoint17_dft_structure_crosswalk.csv')
    paths['discrete_image_barrier_matches_index']=paths.barrier_difference_eV.abs()<1e-5
    paths['energy_correspondence_status']=np.where(paths.discrete_image_barrier_matches_index,
        'matches discrete image barrier','index exceeds discrete maximum; inspect interpolation and source energy convention before rate use')
    csv('dft_path_crosswalk',paths)
    protocols(); labels=ontology_and_empty_outputs(); audit,proxy=benchmarks(); literature(); gates=readiness()
    figures(audit,proxy,index)
    # Imports are delayed so the reference/data audit can be rerun independently.
    from checkpoint17_notebook import build_notebook,write_report,write_evidence
    write_evidence(ROOT); build_notebook(ROOT); write_report(ROOT,paths,structures,gates)
    after={p:sha(ROOT/p) for p in before}; assert before==after,'Historical artifact modified'
    outputs=[p for p in R.glob('checkpoint17*') if p.is_file() and p.name!='checkpoint17_run_manifest.json']
    outputs += [p for p in F.glob('*') if p.is_file()]+[ROOT/'Ionic_Mobility_XGBoost.ipynb',R/'Day15_DFT_Aligned_Ionic_Mobility_XGBoost.md']
    manifest=dict(checkpoint=17,status='implementation_complete_training_blocked',input_git_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        output_git_commit=None,archive_path=str(args.archive),archive_sha256=sha(args.archive),frozen_input_hashes=before,
        historical_integrity_verified=True,DFT_protocol='LiTraj_PBE_nonspin_520_Gamma_v1',target='log10_mu_charge_cm2_Vs',
        seeds=list(range(8)),KMC_settings={'events':[2000,8000],'equilibration_events':100,'blocks':20,'supercell_sides':[3,4],'benchmark_only':True},
        accepted_mobility_labels=0,training_performed=False,validation_groups=[],package_versions={},
        reference_versions={'access_date':'2026-11-29','master_sha256':sha(REF/'references_master.csv'),
                            'metadata_cache_sha256':sha(REF/'metadata_cache.json'),
                            'verification_status_counts':pd.read_csv(REF/'references_master.csv').verification_status.value_counts().to_dict()},
        archive_audit={'paths':len(paths),'material_ids':int(paths.material_id.nunique()),
                       'exact_initial_configurations':int(paths.initial_structure_sha256.nunique()),
                       'discrete_barrier_index_mismatches':int((~paths.discrete_image_barrier_matches_index).sum())},
        output_hashes={str(p.relative_to(ROOT)):sha(p) for p in outputs})
    import importlib.metadata
    for package in ['numpy','pandas','scipy','ase','xgboost','scikit-learn','nbformat','nbclient','matplotlib']:
        try: manifest['package_versions'][package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError: pass
    from src.transport.mobility_xgboost import CONFIG
    manifest['model_parameters']=CONFIG; manifest['python']=platform.python_version()
    (R/'checkpoint17_run_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Checkpoint17 built; collective mobility training gate closed',flush=True)

if __name__=='__main__': main()
