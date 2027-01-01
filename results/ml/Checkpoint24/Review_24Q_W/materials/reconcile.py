"""Offline historical provenance. Read-only comparison to the portable register."""
from pathlib import Path
import argparse, collections, csv, hashlib, io, json, math, os, re, statistics, subprocess, sys, zipfile, gzip
from decimal import Decimal

B = Path(__file__).resolve().parent
rev = {
    'main':'33cc58912ee826a71eff970a8995e92d24bee163',
    '23F':'f81f3e0fe502733f06af52f72a0bdb676c91f2e3',
    '23T':'ead089da7d9dcb8a99208f6524108175b32f2a00',
    '23V':'f0ee872501f5a510f7071e58eae80337bd8da129',
    '24F':'c6d238e9e673965a8b028e5a1d8188564b5eda97',
}
def sha(data):
    return hashlib.sha256(data).hexdigest()
def csvrows(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def table(rows):
    b=io.StringIO(newline='')
    w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return b.getvalue().encode()
def one(items):
    a,=items
    return a
def parseargs():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,required=True,help='existing historical research repository with local results')
    p.add_argument('--p24',type=Path,required=True,help='Review_24P_W')
    p.add_argument('--bridge',type=Path,required=True,help='24Q EBSD supplement')
    return p.parse_args()

def gather(args):
    import numpy as np
    a=args.archive
    files=[]
    def track(name,src,path,data):
        files.append(dict(id=name,origin=src,path=str(path),bytes=len(data),sha256=sha(data)))
        return data
    def git(name,key,path):
        env=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0')
        data=subprocess.check_output(['git','-C',str(a),'cat-file','blob',rev[key]+':'+path],env=env)
        return track(name,rev[key],path,data)
    def local(name,key,path):
        folder={'24P':args.p24,'bridge':args.bridge,'local':a}[key]
        return track(name, '48927dfea110fa1304e17f8770af935e157cba44 / Review_24P_W' if key=='24P' else key,
                     path,(folder/path).read_bytes())
    def folder(key):
        return one((a/'results/ml'/('Checkpoint'+key[:2])).glob(key+'_*')).relative_to(a).as_posix()+'/'
    def run(key):
        return one((a/folder(key)).glob('run_*')).relative_to(a).as_posix()+'/'
    def work(name,path):
        return local(name,'local',path)
    n=folder('22N')
    f,t,v=map(folder,('23F','23T','23V'))
    s=folder('23S')+'data/'
    short='results/ml/Checkpoint24/Review_24F/'
    g=run('24F')
    q=run('24D')+'input/'
    i='results/ml/Checkpoint24/24C_Integrated_Calibration_and_Inverse_Design/run_20261216_075419/input/24C_Integrated_Kit/'
    e='results/ml/Checkpoint24/24C_Electrochemical_Curves_and_Fast_Charging/run_20261216_064941/env/Lib/site-packages/pybamm/input/parameters/lithium_ion/Chen2020.py'
    path=n+'data/Dataset_P_Qualified_Profile_Ranges_v1.csv'
    data=git('22N','main',path)
    assert work('22N disk',path).replace(b'\r\n',b'\n')==data.replace(b'\r\n',b'\n')
    ref=json.loads(local('bridge result','bridge','dft_audit.json'))
    code=local('bridge audit','bridge','check_dft.py')
    assert sha(code)=='beea4a2820df943107b76f0a0dd6c5203c1d5e4637df82c58f24b3d838f1f1eb'
    print('22N',sha(data),len(data),flush=True)
    assert sha(data)==ref['sha256']
    # Evaluate the pinned audit on the Git blob through a read-only mock of read_bytes.
    from unittest.mock import patch
    from contextlib import redirect_stdout
    buf=io.StringIO()
    with patch.object(sys,'argv',['check_dft.py','--table','22N.csv']),patch.object(Path,'read_bytes',return_value=data),redirect_stdout(buf):
        exec(compile(code,'check_dft.py','exec'),{'__name__':'__main__'})
    assert json.loads(buf.getvalue())==ref
    lic=git('LiTraj license','main','results/ml/Checkpoint21/Literature/sources/LICENSE.LiTraj')
    labels=csvrows(data)
    reg=csvrows(git('22N registry','main',n+'path_identity_registry.csv'))
    manifest=csvrows(git('21 paths','main','results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv'))
    imgs=csvrows(git('18 images','main','results/ml/checkpoint18_litraj_named_image_energies.csv'))
    keyed={r['source_record_id']:r for r in reg}
    by_path={r['source_record_id']:r for r in manifest}
    tracks=collections.defaultdict(list)
    for img in imgs:
        tracks['LiTrajDFT:'+img['edge_id']].append(img)
    print('join',len(labels),len(keyed),len(by_path),len(tracks),len(imgs),flush=True)
    assert len(labels)==len(keyed)==len(reg)==1681
    derived=[]
    for r in labels:
        key=r['source_record_id']
        k=keyed[key]
        m=by_path[key]
        z=sorted(tracks[key],key=lambda w:int(w['image_index']))
        assert m['DFT_member_sha256']==k['DFT_member_sha256']
        assert m['initial_member_sha256']==k['initial_member_sha256']
        assert len(z)==int(k['DFT_image_count'])==int(m['DFT_image_count'])
        assert all(int(w['image_index'])==j and w['source_trajectory_sha256']==m['DFT_member_sha256'] and
                   w['source_member']==m['DFT_member'] for j,w in enumerate(z))
        assert abs(float(m['DFT_original_profile_range_eV'])-float(r['target_eV']))<1e-10
        assert k['XC']=='PBE nonspin source protocol' and r['mobile_ion']=='Li' and r['units']=='eV'
        energies=[Decimal(w['archived_energy_eV']) for w in z]
        row={x:r[x] for x in ['source_record_id','formula','normalized_composition','spacegroup_symbol','candidate_id',
                             'target_eV','strict_directional_barrier_qualified']}
        row.update(trajectory_sha256=k['DFT_member_sha256'],from_first_eV=' '.join(str(x-energies[0]) for x in energies),
                   forward_eV=k['DFT_forward_eV'],reverse_eV=k['DFT_reverse_eV'],min_internal=k['DFT_minimum_internal'])
        derived.append(row)
    lmso={}
    for r in derived:
        if r['candidate_id']!='LMSO': continue
        key=r['source_record_id'].replace(':','_')
        for state in ('initial','final'):
            path='results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/structures/'+key+'_'+state+'.json'
            structure=json.loads(git(key+' '+state,'main',path))
            counts=collections.Counter(site['species'][0]['element'] for site in structure['sites'])
            if state=='initial':lmso[key]=dict(counts)
            else:assert counts==lmso[key]
    print('LMSO cell composition',lmso,flush=True)
    def vdata(name):
        return csvrows(git('23V '+name,'23V',v+'data/'+name+'.csv'))
    def report(key,prefix,title):
        git(key+' '+title,key,prefix+'reports/'+title+'.md')
    report('23V',v,'DFT_Convergence_and_Migration_Report')
    report('23V',v,'Multiscale_Parameter_Transfer_Report')
    migration=vdata('Migration_Path_Registry')
    tensor=vdata('Diffusion_Tensor_Registry')
    md=vdata('MD_Exposure')
    dftr=vdata('DFT_Calculation_Manifest')
    vdata('Multiscale_Parameter_Transfer_Manifest')
    materials=[r for r in vdata('Material_Registry') if r['material_id'] in ('NMC811','Li2MnSiO4','LiCoO2')]
    coverage=csvrows(work('23V coverage',v+'sources/DFT_Coverage.csv'))
    hits=csvrows(work('23V hits',v+'sources/Composition_Hits.csv'))
    lookup={r['source_record_id']:r for r in labels}
    for x in hits:
        row=lookup[x['record']]
        assert x['formula']==row['formula'] and abs(float(x['range_eV'])-float(row['target_eV']))<1e-8
    phys=csvrows(work('23T materials',t+'sources/Material_Specific_Physical_Parameter_Database.csv'))
    lattice=[r for r in phys if r['source'] in ('S16','S26')]
    bands={}
    for method in ('NEB5','CI5'):
        summary=one(x for x in dftr if x['label']==method)
        def raw(filename):
            return work('23V '+method+' '+filename,v+'electronic/'+method+'/'+filename)
        inp,out=raw('neb.in'),raw('neb.out')
        assert sha(inp)==summary['input_hash'] and sha(out)==summary['output_hash']
        assert b'convergence achieved' in out and b'JOB DONE.' in out
        images=[list(map(float,r.split())) for r in raw('u.dat').splitlines() if r.strip()]
        archived=vdata(method)
        assert len(images)==len(archived)==5
        for (z,en,err),row in zip(images,archived):
            assert abs(en-float(row['eV']))<1e-10 and abs(err-float(row['error']))<1e-10
        bands[method]=dict(run=summary,images=archived)
    for p in csvrows(work('23V pseudo registry',v+'sources/Pseudopotential_Registry.csv')):
        assert sha(work('23V '+p['element'],v+'electronic/pseudopotentials/'+p['file']))==p['sha256']
    print('23V both band receipts and pseudopotentials verified',flush=True)
    report('23F',f,'Literature_and_Data_Provenance')
    report('23F',f,'Technical_Report')
    mask=git('23F masks','23F',f+'sources/Site5_Native_Masks.npz')
    with np.load(io.BytesIO(mask),allow_pickle=False) as m:
        windows={k:m[k].shape for k in m.files}
    report('23T',t,'Experimental_Data_Assessment')
    report('24F',short,'Transport')
    git('24F provenance','24F',short+'results/Provenance.csv')
    sources=csvrows(git('23T inputs','23T',t+'data/Source_Manifest.csv'))
    def registered(file):
        r=one(row for row in sources if row['input']==file)
        data=work('23T '+file,t+'sources/'+file)
        assert sha(data)==r['sha256'] and work('23S '+file,s+file)==data
        return csvrows(data)
    database=registered('EBSD_Grain_Parameter_Database.csv')
    stereo=registered('EBSD_Stereology_Scenarios.csv')
    history=json.loads(work('23S native receipt',folder('23S')+'sources/Site5_Orientation_Provenance.json'))
    for k in ('source','registration'):
        history[k]=history[k].replace(chr(92),'/')
    native=work('23S native channels',folder('23S')+'sources/Site5_Native_Orientation_Channels.npz')
    reg23c=work('23C registration',history['registration'].replace(chr(92),'/'))
    assert sha(reg23c)==history['registration_sha256'] and sha(native)==history['compact_sha256']
    work('23C metadata',folder('23C')+'sources/EBSD_18037709_metadata.json')
    work('23S segmentation code',folder('23S')+'scripts/ebsd23s.py')
    quality=json.loads(work('23S counts',s+'EBSD_Full_Field_Qualification.json'))
    seg=csvrows(work('23S segmentation',s+'EBSD_Segmentation_Sensitivity.csv'))
    rawmap=work('23S map',s+'EBSD_Full_Field.npz')
    section=git('24F section','24F',short+'figures/data/06_Section.npz')
    bundle=work('24F archive',g+'24F_Review.zip')
    assert sha(bundle)=='0bbd64d44dc0a01561d5c932fb80a53653c74c392dad14296ba3a85680eebcb1'
    with zipfile.ZipFile(io.BytesIO(bundle)) as b:
        assert b.read('figures/data/06_Section.npz')==section
        track('24F operator','24F archive','scripts/tensor.py',b.read('scripts/tensor.py'))
    del bundle
    with np.load(io.BytesIO(section),allow_pickle=False) as z,np.load(io.BytesIO(rawmap),allow_pickle=False) as m:
        # 24F may store grain[y,x] or its transpose. Check the two mappings explicitly.
        crop=m['grains'][102:118,286:302]
        matches=[name for name,x in [('yx',crop),('xy',crop.T)] if np.array_equal(z['grain'],x)]
        print('24F section',matches,z['labels'],flush=True)
        assert len(matches)==1
        focus={}
        for label,rot in zip(z['labels'],z['rotations']):
            r=one(x for x in database if int(x['grain'])==label)
            mat=np.array([[float(r['R'+str(i)+str(j)]) for j in range(3)] for i in range(3)])
            assert np.allclose(mat,rot,rtol=0,atol=2e-7)
            focus[str(label)]=dict(row=r,patch_pixels=int((crop==label).sum()),rotation=rot.tolist())
    db_inner=[r for r in database if r['edge_truncated']=='False']
    assert len(database)==quality['retained_grains'] and len(db_inner)==quality['interior_grains']
    assert sum(int(x['pixels']) for x in database)==quality['retained_pixels']
    diameter=sorted(float(r['section_eq_diameter_um']) for r in db_inner)
    dim=np.quantile(diameter,[.1,.25,.5,.75,.9]).tolist()
    assert np.allclose(dim,[float(stereo[2]['q'+str(k)]) for k in [10,25,50,75,90]])
    atlas=csvrows(work('23S contacts',s+'Grain_Boundary_Character_Atlas.csv'))
    boundary=one(r for r in atlas if (r['a'],r['b'])==('26712','30428'))
    assert len(atlas)==quality['grain_pairs']
    work('23T evidence registry',t+'sources/Experimental_Evidence_Registry_23S.csv')
    ebsd=dict(boundary=boundary,registration=json.loads(reg23c)['best_band_contrast_match'],source=history,windows=windows,
              summary=quality,segmentation=seg,stereology=stereo,diameter_quantiles_um=dim,patch_layout=matches[0],grains=focus)
    for fn in ['METHOD.md','fv.py','shape.py','solver.py','experiment.py']:
        local('24P '+fn,'24P','physics/'+fn)
    for fn in ['DATA_PROVENANCE.csv','kuhn/SOURCE.md','mj1/FINDINGS.md','mj1/README.md','POSTER_DECISION.md']:
        local('24P '+fn,'24P',fn)
    gr=csvrows(gzip.decompress(local('24P temperature by command','24P','kuhn/groups.csv.gz')))
    temperature=dict(groups=len(gr),T_min_C=min(float(r['T_min_C']) for r in gr),T_max_C=max(float(r['T_max_C']) for r in gr))
    print('Kuhn temperature',temperature,flush=True)
    # Compact excerpts sufficient to check the disputed composition and thickness.
    screen=csvrows(work('24I Kuhn screen',run('24I')+'results/Source_screen.csv'))
    evidence=[]
    for k in ['15536952','15537295','15544458']:
        r=one(x for x in screen if x['doi'].endswith('.'+k))
        txt=r['abstract']
        m=re.search('Working Electrode Property.*?Electrode Thickness / µm 73',txt)
        assert m and 'NCM-831205' in m[0] and 'LiNi0.83Co0.12Mn0.05O2' in m[0] and '2327' in txt
        evidence.append(dict(doi=r['doi'],title=r['title'],working=m[0],member=[w for w in txt.split() if '2327' in w][:3],
                             cell=txt[m.end():txt.index('Nominal Capacity / mAh 12')+24] if 'Nominal Capacity / mAh 12' in txt else 'truncated'))
    lg=work('24D Kuhn parameters',q+'lg_mj1.py')
    assert sha(lg)=='6712774cde0b01eca1cc497205b571f2925260014bcb26de9c83cbe326e3226b'
    # Source code is read as plain text.
    def lines(data,numbers):
        text=data.decode('utf-8-sig').splitlines()
        return {str(n):text[n-1].strip() for n in numbers}
    priors=lines(lg,[1275,1276,1292,1347,1350,1351,1352,1353,1364,1365,1366,1370,1373,1374,1379,1384,1385,1386])
    priors.update({str(n):s.strip() for n,s in enumerate(lg.decode('utf-8-sig').splitlines(),1)
                   if '0.92 * (1 - par["Positive electrode porosity"]' in s or '5.26 mAh/cm' in s or
                   '0.5 * par["Maximum concentration in positive electrode' in s})
    assert 'NMC-830512' in priors['1347'] and '74e-6' in priors['1350']
    kim=work('24D Kim metadata',q+'README.txt')
    index=csvrows(work('24D Kim index',q+'file_index.csv'))
    initial=[r for r in index if r['Test']=='Initial']
    assert len(initial)==8
    ctx=json.loads(work('24C engineering model',i+'reference_curves/data/model.json'))
    work('24C engineering balance',i+'simulate.py')
    chen=work('Chen2020 source',e)
    assert b'63104.0' in chen and b'4e-15' in chen
    chen_lines={str(n):s.strip() for n,s in enumerate(chen.decode().splitlines(),1)
                if any(part in s for part in ('m_ref =','E_r =','return m_ref','electrode charge transfer coefficient',
                    'Initial concentration in electrolyte','1.5 + 3.329','D_c_e =','Thermodynamic factor','EC:EMC (3:7)',
                    'electrode conductivity [S.m-1]'))}
    chen_parameters={name:float(x) for name,x in re.findall(r'"([^"\n]+)": ([-+.\deE]+),',chen.decode())
                     if re.search('porosity|active material volume fraction|electrode thickness|Electrode width|Electrode height|particle radius|Maximum concentration|particle diffusivity|Separator thickness|transference number|connected in parallel',name)}
    results=dict(bridge=ref,coverage=coverage,hits=hits,lattice=lattice,bands=bands,migration=migration,tensors=tensor,exposure=md,materials=materials,
                 lmso=lmso,ebsd=ebsd,kuhn=evidence,lg_mj1_lines=priors,kim_initial=initial,
                 kuhn_temperature=temperature,chen2020=chen_parameters,chen_source_lines=chen_lines,model=ctx)
    return {'sources.csv':table(files),'profiles.csv.gz':gzip.compress(table(derived),mtime=0),
            'register.json':(json.dumps(results,ensure_ascii=False,indent=1)+'\n').encode(),'LICENSE.LiTraj':lic}

def main():
    args=parseargs()
    output=gather(args)
    for name,data in output.items():
        print(name,len(data))
        if name.endswith('.gz'):
            assert gzip.decompress((B/name).read_bytes())==gzip.decompress(data),name
        else:
            assert (B/name).read_bytes()==data,name
    print('Verified historical source joins and archive identities')
if __name__=='__main__':
    main()

