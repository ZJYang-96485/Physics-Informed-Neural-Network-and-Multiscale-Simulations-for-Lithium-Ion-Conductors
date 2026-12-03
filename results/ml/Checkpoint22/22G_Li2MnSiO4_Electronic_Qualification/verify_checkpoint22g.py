"""Scientific geometry/provenance/authorization checks;no physical calculation."""
import sys,json,hashlib,re,ast
import numpy as np
import pandas as pd
import nbformat
from pymatgen.core import Structure
from common import ROOT,OUT,F,now,sha,dump,verify_preservation
sys.dont_write_bytecode=True
def main():
    tests=[]
    def check(name,value,detail):
        tests.append(dict(test=name,passed=bool(value),detail=detail))
        assert value,(name,detail)
    load=lambda n:json.loads((OUT/n).read_text())
    read=lambda n:pd.read_csv(OUT/n)
    structures={k:Structure.from_dict(load('structures/'+v+'.json')) for k,v in dict(
      parent='mp559240_parent32_unrelaxed',full='mp559240_pristine128_unrelaxed',IS='vacancy5_IS127_unrelaxed',FS='vacancy3_FS127_unrelaxed').items()}
    p,full,a,b=(structures[k] for k in ['parent','full','IS','FS'])
    check('correct32/128/127 populations',[len(p),len(full),len(a),len(b)]==[32,128,127,127] and a.composition.get_el_amt_dict()=={'Li':31.,'Mn':16.,'Si':16.,'O':64.},'No synthetic energy or force is attached')
    source=Structure.from_dict(json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text())['mp-559240'])
    check('original parent geometry/order preserved',p.species==source.species and np.array_equal(p.frac_coords,source.frac_coords) and np.array_equal(p.lattice.matrix,source.lattice.matrix),'New site properties only;source untouched')
    sites=read('supercell_site_mapping.csv');mp=read('initial_final_endpoint_mapping.csv')
    check('bijective128 replica mapping',len(sites)==128 and sites.site_uid.is_unique and sites.groupby('native_parent_index').size().eq(4).all(),'Every native atom maps to four integer replicas')
    for r in sites.itertuples():
        v=full[r.supercell_index].frac_coords@np.diag([2,2,1])-p[r.native_parent_index].frac_coords
        assert np.allclose(v,[r.translation_a,r.translation_b,r.translation_c],atol=1e-10,rtol=0)
    check('integer replica closure',True,'Recomputed from native and supercell coordinates')
    check('same atom identities and order',a.species==b.species and a.site_properties==b.site_properties and mp.atom_uid.is_unique and len(mp)==127,'Final occupied-site identity distinguished from original moving-atom identity')
    changed=np.linalg.norm((b.frac_coords-a.frac_coords)@a.lattice.matrix,axis=1)>1e-10
    check('one explicitLi mover',changed.sum()==1 and np.array_equal(changed,mp.is_moving_Li) and a[np.flatnonzero(changed)[0]].specie.symbol=='Li','All126 other atoms stationary in candidate endpoints')
    g=load('structure_preparation_summary.json');k=g['moving_endpoint_atom_index']
    vec=(b.frac_coords[k]-a.frac_coords[k])@a.lattice.matrix
    check('native edge and zeroimage preserved',np.allclose(vec,(p.frac_coords[5]-p.frac_coords[3])@p.lattice.matrix,atol=1e-10,rtol=0) and g['explicit_periodic_image']==[0,0,0],'No MIC replacement or geometric midpoint substitute')
    archived=read('archived_initializer_geometry_crosswalk.csv')
    check('shared centering/permutation matches archive',len(archived)==2 and archived.exact_initializer_geometry_match.all() and archived.same_mapping_applied_to_both_endpoints.all() and archived.mapped_max_periodic_residual_A.max()<1e-6 and archived.new_index_to_archived_index.nunique()==1,'Common IS-derived transform also verifiesFS;not independent permutations')
    basis=load('parent_basis_mapping.json')
    check('prototype not exact coordinate claim',basis['MP_atoms']==32 and basis['experimental_atoms']==16 and abs(basis['MP_minus_experimental_volume_per_atom_percent']-4.051147934168031)<1e-8 and not basis['exact_coordinate_identity'],'16atom experimental and32atom MP bases remain distinct')
    seeds=read('magnetic_seed_registry.csv');old=pd.read_csv(ROOT/'results/ml/checkpoint18_proposed_magnetic_initializations.csv').set_index('proposal_id')
    for r in seeds.itertuples():
        s={'parent32':p,'IS127':a,'FS127':b}[r.configuration]
        initial=json.loads(old.loc[r.seed_id,'MAGMOM_initialization_muB']);mag=json.loads(r.initial_moments_muB_json)
        assert mag==[initial[x.properties['native_parent_index']] for x in s]
    check('four CP18 seed classes propagated',len(seeds)==12 and seeds.seed_id.nunique()==4 and not seeds.executed.any() and not seeds.NUPDOWN_fixed.any(),'No inferred final spin state or exhaustiveness claim')
    aliases=read('QE_magnetic_type_mapping.csv')
    check('QE spin aliases consistent',set(aliases[aliases.element.eq('Mn')].proposed_QE_type_label)=={'Mn1','Mn2'} and aliases.same_element_PP_hash_required.all() and not aliases.executed.any(),'Short distinct labels;allMn aliases require same PP/U')
    holes=read('hole_localization_candidate_registry.csv')
    check('geometric hole proposals not assigned',len(holes)==4 and not holes.electronic_evidence_available.any() and not holes.oxidation_state_assigned.any(),'No O-centered state or MnIII conclusion generated')
    cfg=read('vacancy_configuration_table.csv')
    check('neutral vacancy and unknown experimentalSOC',cfg.net_cell_charge_e.eq(0).all() and cfg.nominal_vacancy_fraction.eq(1/32).all() and cfg.experimental_SOC.isna().all() and cfg.neutral_electron_count.isna().all(),'No arbitrary charged-cell correction or approvedNELECT')
    meta=load('sources/QE_candidate_UPF_header_metadata.json');pp=read('QE_pseudopotential_candidate_registry.csv')
    for row in meta:
        assert row['status']=='header recovered' and row['bytes_read']<=16384 and row['full_UPF_sha256'] is None
        assert row['header']['element'].strip()==row['element'] and row['header']['pseudo_type']=='PAW'
        assert not row['full_payload_downloaded_or_saved'] and not row['approved_for_execution']
    check('four boundedPP metadata prefixes',len(meta)==4 and len(pp)==4 and pp.payload_sha256.isna().all() and not pp.approved_for_execution.any(),'Prefix hash is not a full-file identity or approval')
    qe=load('QE_candidate_technical_feasibility.json')
    val=dict(zip(pp.element,pp.ZVAL));N=lambda l,m,s,o:l*val['Li']+m*val['Mn']+s*val['Si']+o*val['O']
    check('conditional candidate electron counts',N(8,4,4,16)==196 and N(32,16,16,64)==784 and N(31,16,16,64)==781 and not qe['electron_counts_are_approved'],'Only inspected candidate headers;not approved electron counts')
    protocol=load('frozen_DFT_protocol.json');user=load('user_execution_constraints.json')
    check('explicit execution gate closed',protocol['selected_engine'] is None and protocol['selected_Ueff_eV'] is None and protocol['NELECT_defect127'] is None and not protocol['explicit_approval_for_physical_execution'] and not user['physical_calculations_authorized_now'],'User steering respected;no VASP/QE substitution or launch')
    acc=load('convergence_acceptance_specification.json');component=acc['proposed_QE_force_component_target_eV_A'];Ry=acc['physical_constants']['Ry_eV'];bohr=acc['physical_constants']['bohr_A']
    check('forcecomponent conversion protects vectornorm',np.isclose(component*np.sqrt(3),.005) and np.isclose(acc['proposed_QE_forc_conv_thr_Ry_bohr']*Ry/bohr,component) and np.linalg.norm([.005]*3)>.005,'Catches direct-unit-conversion-only acceptance failure')
    mesh=read('kpoint_convergence_candidates.csv')
    for r in mesh.itertuples():assert np.array_equal(np.array(json.loads(r.supercell_mesh_json))*[2,2,1],json.loads(r.parent_mesh_json))
    check('exact kmesh folding proposals',len(mesh)==3 and not mesh.selected.any() and not mesh.executed.any(),'Even parent dimensions avoid unmatched reciprocal sampling')
    for file in ['per_run_convergence_manifest.csv','energy_force_summary.csv','magnetic_polaron_state_comparison.csv','resource_usage.csv']:assert read(file).empty
    check('no fabricated physical results',True,'Four actual-result CSVs contain zero data rows;planned proposals are separate')
    usage=load('resource_and_failure_log.json')
    check('zero physical resource usage',usage['DFT_jobs']==0 and usage['core_hours']==0 and usage['SCF_iterations']==0 and usage['completed_DFT_calculations']==0,'Not-started separated from failed/incomplete')
    refs=read('literature_phase_protocol_registry.csv')
    check('U and phase boundaries retained',not refs.transfers_P21n_order_to_Pmn21.any() and set(read('U_sensitivity_registry.csv').Ueff_eV)=={0.,3.,5.} and not read('U_sensitivity_registry.csv').selected.any(),'No invented unique U or P21n spin order')
    for r in load('sources/QE76_retrieval_receipts.json'):
        b=(OUT/r['path']).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha'];assert sha(OUT/r['path'])==r['sha256']
    check('officialQE76 documentation byte verified',True,'Four exact source Git blobs;not evidence of installed WSL binary')
    noinputs=[p for p in OUT.rglob('*') if p.is_file() and (p.name in ['INCAR','KPOINTS','POTCAR','POSCAR'] or p.suffix.lower() in ['.upf','.slurm','.pbs','.in'])]
    check('no actualDFT decks orPP payloads',not noinputs,'Geometry JSONs and review specs only;no execution engine available or approved')
    for file in OUT.glob('*.py'):
        tree=ast.parse(file.read_text());imports=[n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        imports += [v.name for n in ast.walk(tree) if isinstance(n,ast.Import) for v in n.names]
        assert not any(n.startswith(('xgboost','sklearn','torch','gpytorch','tensorflow')) for n in imports)
    check('no modelimports',True,'Only structure/evidence analysis and review execution')
    nb=nbformat.read(OUT/'Checkpoint22G_Review.ipynb',as_version=4);code=[c for c in nb.cells if c.cell_type=='code']
    check('executed notebook without errors',all(c.execution_count for c in code) and not any(o.output_type=='error' for c in code for o in c.outputs),f'{len(code)} review-only code cells')
    preserved=verify_preservation()
    check('prior files andHEAD preserved',not preserved['changed_prior_files'] and not preserved['outside_checkpoint_changes'] and preserved['HEAD_unchanged'],f"{preserved['protected_files']} protected files")
    for file in OUT.glob('Checkpoint22G_*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            if target=='verification_tests.json' or target.startswith('http'):continue
            assert (OUT/target.split('#')[0]).exists(),(file,target)
    check('nine report local links valid',len(list(OUT.glob('Checkpoint22G_*.md')))==9,'Reports resolve locally;testlog written on successful completion')
    dump('verification_tests.json',dict(verified_UTC=now(),test_count=len(tests),passed=sum(t['passed'] for t in tests),failed=0,tests=tests))
    print(json.dumps(dict(tests=len(tests),passed=len(tests),protected_files=preserved['protected_files'])))
if __name__=='__main__':main()
