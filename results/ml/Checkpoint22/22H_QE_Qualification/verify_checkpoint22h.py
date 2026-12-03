"""Static qualification and safe importer tests;no engine/physical simulation."""
import sys,json,re,hashlib,ast,subprocess,copy
from pathlib import Path
import numpy as np
import pandas as pd
import nbformat
from common import ROOT,OUT,G,now,sha,dump,preserve
from audit_UPFs import parse_upf,is_pbe
from integrate_wsl_diagnostics import evaluate
from collect_wsl_diagnostics import command
sys.dont_write_bytecode=True

def main():
    checks=[]
    def check(name,value,detail):
        checks.append(dict(test=name,passed=bool(value),detail=detail));assert value,(name,detail)
    csv=lambda n:pd.read_csv(OUT/n)
    js=lambda n:json.loads((OUT/n).read_text())
    ids=csv('full_PP_identity_registry.csv');check('14 completefile identities',len(ids)==14 and ids.PP_id.is_unique and ids.full_sha256.is_unique,'Same-name differing bytes remain separate')
    for r in ids.itertuples():
        p=Path(r.path);assert p.is_relative_to(OUT/'local_upf_cache')
        assert sha(p)==r.full_sha256 and hashlib.md5(p.read_bytes()).hexdigest()==r.full_MD5
        d=parse_upf(p);assert d['radial_arrays_integrity'] and d['functional_PBE'] and d['ZVAL']==r.ZVAL
    check('fullbytes/radial contents independently rechecked',True,'FullSHA256/MD5 and completelegacy/XML content parsing;no prefix substitute')
    check('PBE naming aliases exact',all(is_pbe(v) for v in ['PBE','SLA PW PBX PBC','SLA PW PBE PBE PBE Exchange-Correlation functional']) and not any(is_pbe(v) for v in ['PBEsol','LDA','SLA PW PSX PSC']),'Shorthand/XML andlegacy PBE components supported;differentfunctionals rejected')
    originals=pd.read_csv(G/'QE_pseudopotential_candidate_registry.csv');available=set(ids.filename)
    check('originalfour retained',set(originals.candidate_filename).issubset(available) and len(originals)==4,'No original source or22G output overwritten')
    lic=csv('license_provenance_registry.csv');check('all payloads publicly licensed and ignored',len(lic)==14 and lic.permitted_research_download.all() and not lic.payload_in_git.any(),'GPL2-or-later PSLibrary;GPL3 GBRV;no restricted files')
    root=json.loads((OUT/'sources/SSSP_record_latest.json').read_text())
    for kind in ['efficiency','precision']:
        name=f'SSSP_1.3.0_PBE_{kind}.json'
        assert 'md5:'+hashlib.md5((OUT/'sources'/name).read_bytes()).hexdigest()==root['files']['entries'][name]['checksum']
    check('pinnedSSSP metadata checksums',True,'Canonical JSON bytes match archive API metadata')
    cross=csv('SSSP_exact_identity_crosswalk.csv');exact=cross[cross.exact_published_file]
    check('exactSSSP quartet identity',len(exact)==8 and exact.groupby('SSSP_protocol').element.nunique().eq(4).all(),'Four exactfiles for each cutoff policy')
    check('same-name mismatches not promoted',len(cross[~cross.exact_published_file])==4 and not cross.loc[~cross.exact_published_file,'validation_transfer_allowed_by_identity'].any(),'Two differing files visible in each of two policies')
    recovered=js('SSSP_exact_member_recovery.json')
    check('canonical archive/member recovery',recovered['archive_checksum_verified'] and len(recovered['members'])==2 and not recovered['archive_saved'],'Streamed archive checksum verified;only exactSi/O retained')
    members=csv('coherent_PP_set_members.csv');sets=csv('coherent_PP_set_comparison.csv')
    check('completecohort coverage',len(sets)==5 and len(members)==20 and members.groupby('set_id').element.nunique().eq(4).all(),'Fivepolicies;no independentsoftfile picking')
    a=members[members.set_id.eq('SSSP130_efficiency')].sort_values('element')
    b=members[members.set_id.eq('SSSP130_precision')].sort_values('element')
    check('efficiency/precision same actualfiles',a.full_sha256.tolist()==b.full_sha256.tolist(),'Cutoff policies not additionalindependentPP evidence')
    for sid,g in members.groupby('set_id'):
        val=dict(zip(g.element,g.ZVAL));calc=lambda l,m,s,o:l*val['Li']+m*val['Mn']+s*val['Si']+o*val['O']
        assert [calc(8,4,4,16),calc(32,16,16,64),calc(31,16,16,64)]==[196,784,781]
    check('conditionalelectron counts useZVAL',sets.parent32_electrons.eq(196).all() and sets.defect127_electrons.eq(781).all(),'Referenceoccupation fractions not substituted for electron count')
    c=csv('Mn_Hubbard_projector_compatibility.csv')
    check('bothMn staticorbital prerequisites',len(c)==2 and c.Mn3s_reference_present.all() and c.Mn3p_reference_present.all() and c.Mn3d_atomic_wfc_present.all() and c.l2_beta_present.all(),'Static support only;no runtime-force claim')
    check('no ghostfree/materialconvergence invention',not sets.ghost_free_proved.any() and not sets.material_converged.any() and not ids.approved_for_execution.any(),'Missing exactghostwindow and oxide/+U validation retained')
    proposal=js('frozen_protocol_proposal.json');old=json.loads((G/'convergence_acceptance_specification.json').read_text())
    check('original acceptance preserved',all(v==old[k] for k,v in proposal['numerical_acceptance'].items()),'Energy1meV/atom,force0.001,magnetic2meV/FU,force norm0.005 unchanged')
    check('U/protocol not authorized',proposal['Ueff_eV_sensitivity']==[0,3,5] and proposal['selected_Ueff_eV'] is None and not proposal['add_J_or_J0'] and not proposal['physical_execution_authorized'],'No transferred preferredU or doublecountedJ')
    resource=csv('resource_estimation_framework.csv');row=resource[(resource.set_id.eq('SSSP130_efficiency'))&resource.structure.eq('parent32')].iloc[0]
    check('dualcutoff resource tradeoff',abs(row.density_grid_scale_vs_original_same_cell-2.623561)<1e-5 and row.wfc_basis_scale_vs_original_same_cell<1,'Lower wavefunction basis doesnotprove lower totalmemory')
    check('no hardware/time estimates invented',resource.fit_on_RTX5080.isna().all() and resource.overnight_completion_estimate.isna().all() and not resource.actual_GPU_memory_known.any(),'WSL actualmeasurements pending')
    pending=evaluate(None)
    check('pending diagnostic cannotqualify',not pending['received'] and all(r['status']=='PENDING' for r in pending['checks']) and not pending['physical_execution_authorized'],'No localMac substitution')
    # Synthetic fixtures exercise importer logic only;not scientific measurements
    # and never written into the actual environment qualification registry.
    fixture=dict(schema='CP22H_WSL_metadata_v1',OS='Linux',kernel='6.6-microsoft-standard-WSL2',WSL_detected=True,
      QE_binary=dict(path='/fixture/pw.x',sha256='a'*64,ELF_magic='7f454c46',executable_bit=True),
      build_metadata=[dict(metadata_lines=['#define QE_VERSION "7.6"','DFLAGS=-D__CUDA -gpu=cc120'])],
      NVIDIA_GPU_metadata=dict(stdout='NVIDIA GeForce RTX 5080,580.1,16384,15000,12.0'),
      NVHPC_compiler=dict(returncode=0,stdout='fixturecompiler'),CUDA_compiler=dict(returncode=0,stdout='fixtureCUDA'),
      GPU_native_code_inventory=dict(stdout='sm_120.cubin'),GPU_PTX_inventory=dict(stdout='compute_120'),
      MPI_version=dict(returncode=0,stdout='fixtureMPI'),host_memory=dict(MemTotal='32000000 kB',MemAvailable='20000000 kB'),
      working_storage=dict(free_bytes=1000000000),ELF_metadata=dict(stdout='NEEDED libcudart.so'),
      physical_calculations=0,QE_executable_invoked=False)
    result=evaluate(fixture)
    check('complete-looking metadata grantsnoapproval',not result['static_environment_qualified'] and not result['physical_execution_authorized'] and not result['GPU_runtime_verified'],'Source/binaryreview and runtime limits explicit')
    wrong=copy.deepcopy(fixture);wrong['NVIDIA_GPU_metadata']['stdout']='NVIDIA GeForce RTX 4080,580.1,16384,15000,8.9'
    check('GPU mismatch flagged',any(r['check']=='RTX5080 architecture' and r['status']=='INCONSISTENT' for r in evaluate(wrong)['checks']),'DifferentGPU cannot be silently accepted as5080')
    malformed=copy.deepcopy(fixture);malformed['QE_binary']='badtype'
    check('malformedfields reported',any(r['check']=='QE_binary' and r['status']=='INCONSISTENT' for r in evaluate(malformed)['checks']),'No guessed missingstructure')
    missing=copy.deepcopy(fixture);missing.pop('build_metadata');missing['QE_binary']['sha256']='prefix'
    rr=evaluate(missing)
    check('missing version and prefixhash rejected',any(r['check']=='QE version7.6' and r['status']=='PENDING' for r in rr['checks']) and any(r['check']=='QE executable path/hash' and r['status']=='PENDING' for r in rr['checks']),'No prefixhash or reportedversion substitution')
    for executable in ['pw.x','ld1.x','hp.x','ph.x','neb.x','cp.x','vasp_std']:
        try:command(['/fixture/'+executable]);raise AssertionError('physical executableallowed')
        except ValueError:pass
    check('collector rejectsphysical executables',True,'Guard tested without invoking them')
    for file in OUT.glob('*.py'):
        tree=ast.parse(file.read_text())
        assert not any(isinstance(n,ast.keyword) and n.arg=='shell' and isinstance(n.value,ast.Constant) and n.value.value is True for n in ast.walk(tree))
    check('importer/collector no shell evaluation',True,'JSONcommands treated as data;argv metadata only')
    # Existing relevant tests are pure identifier/periodic-geometry tests,not old
    # checkpoint mains or material KMC/DFT tests that would violate boundaries.
    env=dict(__import__('os').environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',PYTHONPATH=str(ROOT))
    logs=[]
    for name in ['test_checkpoint18_batch_periodic.py','test_checkpoint18_identifiers.py']:
        run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/transport','-p',name,'-v'],cwd=ROOT,env=env,capture_output=True,text=True,timeout=60)
        logs.append(name+'\n'+run.stdout+run.stderr);assert run.returncode==0,logs[-1]
    (OUT/'existing_test_log.txt').write_text('\n'.join(logs))
    check('existingperiodic/identifier tests pass',True,'6 existing read-only geometry/identifier checks;no previousreport/runtime rewritten')
    nb=nbformat.read(OUT/'Checkpoint22H_Review.ipynb',as_version=4);cells=[c for c in nb.cells if c.cell_type=='code']
    check('executed reviewnotebook',all(c.execution_count for c in cells) and not any(o.output_type=='error' for c in cells for o in c.outputs),f'{len(cells)} reviewcode cells;no physical calculation')
    prose='\n'.join(c.source for c in nb.cells if c.cell_type=='markdown')
    check('notebook equations retain literal LaTeX',
          all(token in prose for token in [r'\frac{U_{\rm eff}}{2}',r'\sum_{I\sigma}',r'\sim',r'6\pi^2'])
          and not any(ord(c)<32 and c not in '\n\t' for c in prose),
          'Hubbard energy and plane-wave scaling render without escaped control characters')
    allowed=OUT/'local_upf_cache'
    for path in allowed.rglob('*'):
        if path.is_file():
            r=subprocess.run(['git','check-ignore',str(path.relative_to(ROOT))],cwd=ROOT,capture_output=True)
            assert r.returncode==0,path
    tracked=subprocess.check_output(['git','ls-files',str(OUT.relative_to(ROOT))],cwd=ROOT,text=True)
    check('payloads ignored and untracked',not any(x.lower().endswith('.upf') for x in tracked.splitlines()),'Every14payload checked against Git ignore;no stage/commit/push')
    preserved=preserve()
    check('CP17-22G andHEAD unchanged',not preserved['changed_prior_files'] and not preserved['outside_checkpoint_changes'] and preserved['HEAD_unchanged'],f"{preserved['protected_files']} protected files")
    for file in OUT.glob('Checkpoint22H_*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            if target=='verification_tests.json' or target.startswith('http'):continue
            assert (OUT/target.split('#')[0]).exists(),(file,target)
    check('eightreport links resolve',len(list(OUT.glob('Checkpoint22H_*.md')))==8,'No duplicate qualification reports')
    dump('verification_tests.json',dict(verified_UTC=now(),test_count=len(checks),passed=len(checks),failed=0,
      inherited_existing_tests=6,synthetic_fixture_scope='importerlogic only;not stored as environment evidence',tests=checks))
    print(json.dumps(dict(checks=len(checks),passed=len(checks),existing_tests=6,protected_files=preserved['protected_files'])))
if __name__=='__main__':main()
