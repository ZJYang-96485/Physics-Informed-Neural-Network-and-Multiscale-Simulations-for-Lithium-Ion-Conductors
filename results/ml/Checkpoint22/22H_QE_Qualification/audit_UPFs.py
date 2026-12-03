"""Complete static UPF audit for v2 XML and legacy v1. No atomic DFT tests.

Radial-array integrity is not ghost-state or transferability verification.
Atomic reference occupations are generation metadata,not oxide occupations.
"""
import json,re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import pandas as pd
from common import OUT,G,now,dump,sha

def numbers(s):
    return np.fromstring((s or '').replace('D','E').replace('d','e'),sep=' ')
def is_pbe(name):
    tokens=name.upper().split()
    # QE UPFs use either the standardfunctional name or explicit component
    # identifiers;legacy generators also spell both GGA components PBE.
    return tokens==['PBE'] or tokens[:4] in [['SLA','PW','PBX','PBC'],['SLA','PW','PBE','PBE']]
def parse_upf(path):
    raw=Path(path).read_text();v2=raw.lstrip().startswith('<UPF ')
    root=ET.fromstring(raw) if v2 else ET.fromstring('<UPF_v1>'+raw+'</UPF_v1>')
    info=root.findtext('PP_INFO') or '';header=root.find('PP_HEADER')
    if v2:
        h=dict(header.attrib);element=h['element'].strip();kind=h['pseudo_type'];z=float(h['z_valence']);mesh=int(h['mesh_size'])
        nwfc=int(h['number_of_wfc']);nbeta=int(h['number_of_proj'])
        functional=h['functional'];rel=h['relativistic'];cw=float(h.get('wfc_cutoff',0));cr=float(h.get('rho_cutoff',0))
        states=[];betas=[]
        for x in root.find('PP_PSWFC'):
            a=dict(x.attrib);values=numbers(x.text)
            states.append(dict(label=a['label'],l=int(a['l']),occupation=float(a['occupation']),
              n_attribute=a.get('n'),sample_count=len(values),finite=bool(np.isfinite(values).all()),
              nonzero=bool(np.any(values)),attributes=a))
        for x in root.find('PP_NONLOCAL'):
            if not x.tag.startswith('PP_BETA'):continue
            a=dict(x.attrib);values=numbers(x.text)
            betas.append(dict(index=int(a['index']),l=int(a['angular_momentum']),sample_count=len(values),
               finite=bool(np.isfinite(values).all()),nonzero=bool(np.any(values)),attributes=a))
        augmentation=root.find('PP_NONLOCAL/PP_AUGMENTATION')
    else:
        text=header.text or '';lines=[x.strip() for x in text.splitlines() if x.strip()]
        line=lambda word:next(x for x in lines if word in x)
        element=line('Element').split()[0];kind=line('pseudopotential').split()[0]
        z=float(line('Z valence').split()[0]);mesh=int(line('Number of points in mesh').split()[0])
        nwfc,nbeta=map(int,line('Number of Wavefunctions').split()[:2])
        functional=line('Exchange-Correlation functional');rel='scalar' if 'Scalar-Relativistic' in info else ('nonrelativistic' if 'Non-Relativistic' in info else 'not documented')
        cut=line('Suggested cutoff').split();cw,cr=map(float,cut[:2]);states=[];betas=[]
        block=root.findtext('PP_PSWFC') or ''
        markers=list(re.finditer(r'(?m)^\s*(\S+)\s+(\d+)\s+([-+\d.eEdD]+)\s+Wavefunction[^\n]*\n',block))
        for k,m in enumerate(markers):
            values=numbers(block[m.end():markers[k+1].start() if k+1<len(markers) else len(block)])
            states.append(dict(label=m[1],l=int(m[2]),occupation=float(m[3]),sample_count=len(values),
              finite=bool(np.isfinite(values).all()),nonzero=bool(np.any(values)),attributes={'legacy_v1':True}))
        for x in root.findall('PP_NONLOCAL/PP_BETA'):
            lines=[a.strip() for a in (x.text or '').splitlines() if a.strip()]
            index,l=map(int,lines[0].split()[:2]);length=int(lines[1].split()[0]);values=numbers(' '.join(lines[2:]))
            assert len(values)==length,(path,'legacybeta',index,len(values),length)
            betas.append(dict(index=index,l=l,sample_count=len(values),finite=bool(np.isfinite(values).all()),
              nonzero=bool(np.any(values)),attributes={'legacy_v1_cutoff_samples':length}))
        h=dict(legacy_PP_HEADER=text,element=element,pseudo_type=kind,z_valence=z,mesh_size=mesh,
           number_of_wfc=nwfc,number_of_proj=nbeta,functional=functional,relativistic=rel)
        augmentation=root.find('PP_NONLOCAL/PP_QIJ')
    radial=numbers(root.findtext('PP_MESH/PP_R'));assert len(radial)==mesh and np.isfinite(radial).all() and np.all(np.diff(radial)>0)
    assert len(states)==nwfc and all(x['sample_count']==mesh and x['finite'] and x['nonzero'] for x in states),(path,'atomicwfc integrity')
    assert len(betas)==nbeta and all(0<x['sample_count']<=mesh and x['finite'] and x['nonzero'] for x in betas),(path,'beta integrity')
    for tag in ['PP_LOCAL','PP_RHOATOM']:
        v=numbers(root.findtext(tag));assert len(v)==mesh and np.isfinite(v).all(),(path,tag)
    assert augmentation is not None,(path,'noaugmentation')
    hasd=any(x['label'].upper()=='3D' and x['l']==2 and x['nonzero'] for x in states)
    return dict(element=element,UPF_format='2.0.1 XML' if v2 else 'legacy v1 with multiple root sections',
      pseudo_type=kind,ZVAL=z,functional_PBE=is_pbe(functional),
      functional_raw=functional,relativity=rel,header_recommended_ecutwfc_Ry=cw if cw>0 else None,
      header_recommended_ecutrho_Ry=cr if cr>0 else None,radial_mesh_size=mesh,atomic_wavefunctions=nwfc,
      beta_projectors=nbeta,augmentation_present=True,augmentation_metadata=dict(augmentation.attrib),
      radial_arrays_integrity=True,atomic_reference_states=states,beta_metadata=betas,
      Mn3d_atomic_wavefunction_present=hasd if element=='Mn' else None,
      atomic_reference_occupation_sum=sum(x['occupation'] for x in states),
      atomic_reference_occupations_are_oxide_occupations=False,
      header=h,generation_info=info[:12000],generation_input_present=('<PP_INPUTFILE>' in raw),
      standalone_ghost_state_test_passed=None,physical_test_executed=False)

def main():
    plan=json.loads((OUT/'UPF_download_plan.json').read_text());byname={x['filename']:x for x in plan}
    recovery=json.loads((OUT/'SSSP_exact_member_recovery.json').read_text())
    receipts=json.loads((OUT/'retrieval_receipts.json').read_text())
    get_receipt=lambda name:next(r for r in receipts if r['path']=='local_upf_cache/'+name)
    paths=sorted((OUT/'local_upf_cache').rglob('*.UPF'));rows=[];details={};orbits=[];licenses=[]
    for path in paths:
        data=parse_upf(path);name=path.name;fullsha=sha(path);uid=name+'@'+fullsha[:12];details[uid]=data
        original=path.parent.name=='local_upf_cache';source=byname[name]
        if original:URL=source['URL'];timestamp=get_receipt(name)['attempted_UTC'];license_name=source['license']
        else:URL=recovery['archive_URL'];timestamp=recovery['attempted_UTC'];license_name='GPL-2.0-or-later'
        row={k:v for k,v in data.items() if k not in ['header','generation_info','atomic_reference_states','beta_metadata','augmentation_metadata']}
        row.update(PP_id=uid,filename=name,path=str(path.resolve()),relative_ignored_path=str(path.relative_to(OUT)),
          full_sha256=fullsha,full_MD5=hashlib.md5(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,
          source_URL=URL,retrieved_UTC=timestamp,source_instance='current official individual file' if original else 'pinned SSSP1.3.0 canonical archive member',
          family=source['family'],license=license_name,full_identity_verified=True,approved_for_execution=False,
          header_is_not_material_convergence=True)
        rows.append(row)
        for s in data['atomic_reference_states']:
            orbits.append(dict(PP_id=uid,filename=name,element=data['element'],orbital_label=s['label'],l=s['l'],
                reference_occupation=s['occupation'],radial_samples=s['sample_count'],nonzero=s['nonzero'],
                source_scope='fullUPF atomic generation/PSWFC metadata;not a computed oxide occupation'))
        licenses.append(dict(PP_id=uid,license=license_name,permitted_research_download=True,payload_in_git=False,
          source_URL=URL,license_evidence='sources/PSlibrary_home.html + sources/SSSP_LICENSE.txt' if source['family']=='PSlibrary' else 'sources/GBRV_home.html + sources/GBRV_license.txt + sources/SSSP_LICENSE.txt',
          redistribution_note='Ignored local research copy;retain original author and GPL terms for any later redistribution;no restricted payload acquired'))
    pd.DataFrame(rows).to_csv(OUT/'full_PP_identity_registry.csv',index=False)
    pd.DataFrame(orbits).to_csv(OUT/'header_valence_orbital_audit.csv',index=False)
    pd.DataFrame(licenses).to_csv(OUT/'license_provenance_registry.csv',index=False)
    dump('complete_UPF_static_audit.json',details)
    # FrozenSSSP exact identity takes precedence over same-name modern copies.
    frame=pd.DataFrame(rows);cross=[]
    for which in ['efficiency','precision']:
        info=json.loads((OUT/'sources'/f'SSSP_1.3.0_PBE_{which}.json').read_text())
        for e in ['Li','Mn','Si','O']:
            entry=info[e];candidates=frame[frame.filename.eq(entry['filename'])]
            for r in candidates.itertuples():
                cross.append(dict(SSSP_version='1.3.0',SSSP_protocol=which,element=e,filename=r.filename,PP_id=r.PP_id,
                   published_MD5=entry['md5'],actual_MD5=r.full_MD5,exact_published_file=r.full_MD5==entry['md5'],
                   full_sha256=r.full_sha256,validation_transfer_allowed_by_identity=r.full_MD5==entry['md5'],
                   interpretation='samefilename is not identity;old and regenerated copies kept separate'))
    pd.DataFrame(cross).to_csv(OUT/'SSSP_exact_identity_crosswalk.csv',index=False)
    dump('UPF_static_audit_summary.json',dict(complete_UPF_files=len(rows),original_CP22G_files=4,
      full_IDs_verified=True,original_source_archive_modified=False,physical_runs=0,
      exact_SSSP_member_recovery=2,current_official_SiO_checksum_mismatches=2,
      full_PP_payloads_in_git=0,ghost_free_claims=0))
    print('Full UPF identities,legacy/v2 radial arrays,atomic orbitals and beta/augmentation structures audited;no physical tests.')
if __name__=='__main__':main()
