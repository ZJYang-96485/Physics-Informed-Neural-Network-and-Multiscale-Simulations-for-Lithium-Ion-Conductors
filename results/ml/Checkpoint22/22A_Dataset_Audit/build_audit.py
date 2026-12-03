"""CP22A: deterministic metadata audit and source-qualified relational registry.

No fitted models, transport conversions, new simulations or formula-only joins.
Original scientific arrays stay in their existing locations; this registry points
to them. Run from any working directory using the repository .venv interpreter.
"""
from pathlib import Path
import sys,json,sqlite3,hashlib,subprocess,re,io
from collections import Counter
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from PIL import Image
from urllib.parse import urlsplit,unquote
OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[3]
sys.path.insert(0,str(OUT))
from repository_audit import verify,event,sha
CP21=ROOT/'results/ml/Checkpoint21/Data'

def clean(v):
    if isinstance(v,(dict,list,tuple)):return json.dumps(v,ensure_ascii=False,default=str)
    if v is None or pd.isna(v):return None
    if isinstance(v,(np.integer,np.floating,np.bool_)):return v.item()
    return v

def csv(name,rows,columns=None):
    d=pd.DataFrame(rows,columns=columns);d.to_csv(OUT/name,index=False);return d

def read(path):return pd.read_csv(ROOT/path,low_memory=False)

SOURCE_ROWS=[
 ('LiTraj_DFT','LiTraj DFT paths','https://doi.org/10.1038/s41524-025-01571-z','1681 paths / 867 distributed IDs / 826 coordinate blocking groups','DFT energy range; not universally directional activation','local original archive and CP21 verified manifests','reuse existing source/repository terms; not re-licensed here','ready for source-domain range task'),
 ('LiTraj_BVSE_paired','Paired original LiTraj preconditioners','https://doi.org/10.1038/s41524-025-01571-z','1681 paired initial profiles','BVSE profile range','CP21 original init images and verified endpoint mapping','reuse original source terms','ready as independent lower-fidelity input'),
 ('LiTraj_BVSE122k','Separate LiTraj BVSE122k','https://doi.org/10.1038/s41524-025-01571-z','122421 rows / 11290 literal IDs; 14525 known-parent source frames checked','BVSE range; not paired preconditioner scalar','existing local source archive and CP21 source-frame audit','reuse original source terms','known-parent source-input reuse only; optimized-path equivalence unverified'),
 ('LiTraj_BVEL','LiTraj BVEL13k','https://doi.org/10.1038/s41524-025-01571-z','12807 structure records','dimension-specific percolation thresholds','local index and original archive','reuse original source terms','auxiliary structure/network-threshold domain only'),
 ('Devi619','Devi literature DFT collection','https://doi.org/10.1038/s41597-025-06196-x','619 originals; historical 284 Li/Na leads; current cathode61 subset','literature-extracted path barrier','local original JSON and CP20B record audit','see original publication and data terms','61 exploratory cathode paths; source protocol heterogeneity retained'),
 ('OBELiX','OBELiX experimental conductivity','https://doi.org/10.1039/D5DD00441A','599 originals;562 cleaned all-split;449 exact training labels;159 verified structure-training pairs','nominal room-temperature solid-electrolyte conductivity','local raw tables, CIF manifest, quality audit','see original dataset terms; local membership retained','control domain; unsuitable as cathode conductivity labels'),
 ('Caltech','CaltechDATA provisional conductivity','https://doi.org/10.22002/23mvv-6gk43','571 raw rows;169 provisional external label rows','experimental conductivity with unresolved protocol/phase','local raw table and provenance reference per row','verify original Caltech record terms before redistribution','original-paper verification required'),
 ('Laskowski','Laskowski provisional supplement labels','https://authors.library.caltech.edu/records/64j4e-7fx68','288 provisional external rows','literature conductivity','local row references; DOI10.1039/d2ee03499a is compilation, not each original measurement','original supplement terms not independently resolved','original-paper verification required'),
 ('MP_electrodes','Materials Project insertion electrodes','https://next-gen.materialsproject.org/','3190 Li/Na computed electrode documents','voltage/capacity/computed electrochemical stability','local MP export;2774 Li/416 Na','Materials Project source and API terms','electrochemical design pool; not transport labels'),
 ('MP_design','MP cathode design pool','data/processed/cathode_mp_design_pool_eda.csv','979 aggregated design-pool rows','derived MP electrochemical/structural metadata','existing local CSV','inherits MP source terms','identity/role review needed for cross-scale links'),
 ('Synthesis','Text-mined synthesis evidence','https://doi.org/10.1038/s41597-019-0224-1','406 formula/publication leads','reported synthesis text leads','local evidence table with original-paper DOI and text-mined conditions','original paper-specific terms; dataset10.6084/m9.figshare.9722159.v3','not a verified synthesis success label'),
 ('UMA','UMA-MLIP CI-NEB archive','https://doi.org/10.6084/m9.figshare.32221506','3195 paths /22365 energy rows; five selected paths35 images locally','UMA energy-derived barriers/KRA; separate fidelity','original source metadata/CSV; CP9/10 structural pilot','CC BY 4.0 per existing source metadata','pilot descriptor tooling only; no verified DFT label expansion'),
 ('CHGNet','Lian Li/Na CHGNet-NEB source','https://doi.org/10.57760/sciencedb.j00113.00321','20320 reported paths /6928 reported materials; metadata only locally','MLIP barriers with separate optional DFT fields','previous metadata/header audit; full archive not acquired','CC BY 4.0 per previous source registry','additional source/path verification required'),
 ('CP18','CP17–18 mobility/KMC infrastructure','src/transport/checkpoint18_transport_ontology.py','7 candidate reports;0 qualified real-material mobility labels','synthetic/reference tests and geometry-only network preparation','existing source modules and CP18 registries','repository code license; inputs retain their source terms','reuse tested tools; no completed real-material transport dataset'),
 ('GITT_EIS','NMC831205 GITT/EIS campaign','https://doi.org/10.5281/zenodo.15537285','2953381 GITT/EIS time rows;5184 companion EIS rows','raw time response and complex impedance; no validated diffusivity','four existing local Parquets; companion DOI15537281','CC BY 4.0 per original metadata','protocol/geometry/SOC review before any derived chemical diffusion'),
 ('A_NMC811','Fuchs et al. virtual NMC811 particles','https://www.nature.com/articles/s43246-024-00728-5','simulated library advertised;0 geometries obtained','synthetic grain/particle morphology; no transport labels','paper downloaded; advertised DOE landing and API returned404','paper CC BY 4.0; geometry license not verified','requires source verification / author request'),
 ('B_NLR','NLR NMC532 electrode microstructures','https://www.nlr.gov/transportation/battery-microstructure-library-data','7 cathode conditions;2 representative TIFFs obtained','electrode geometry; CBD computationally reconstructed','official HTML, complete notice, binary and three-phase TIFFs','NLR complete data/software notice; DOE/NLR/ALLIANCE credit','ready after preprocessing; missing matched machine-readable transport labels'),
 ('C_BIL','Battery Imaging Library','https://batteryimaginglibrary.com/','128 catalogue scans;8 selected scan metadata records;no indexed 3D volume obtained','multimodal experimental imaging metadata','original official GitHub catalogue; individual Zenodo API records','code MIT; verified records CC BY 4.0 plus academic/commercial-use note','grain analysis requires indexing and registration'),
 ('D_LCO1200','Zhang et al. synthetic LCO','https://doi.org/10.1016/j.jpowsour.2026.240694','1200 reported synthetic cases;0 actual cases obtained','random-walk pore effective diffusivity/tortuosity','Crossref verified; publisher direct request403; data files not verified','Crossref publisher policies are not a dataset reuse license','requires original geometry/parameter/output access verification'),
 ('E_UCL4D','UCL NMC811 sequential nanotomography','https://doi.org/10.5522/04/22120061.v1','2 TIFFs listed,830358194 total bytes;metadata only','experimental pristine/charged geometry and cracking','original Figshare metadata; no stacks downloaded','CC BY 4.0','ready after selective acquisition and registered image processing'),
 ('E_EBSDstrain','Wang et al. cathode strain EBSD','https://doi.org/10.1038/s41467-025-68166-6','2 source files listed;metadata only','experimental EBSD/strain with electrochemical context','Figshare30879488;425979433-byte XLSX and3568917716-byte ZIP','CC BY 4.0 on Figshare record','promising source; file format/specimen linkage still requires verification'),
]

DDL='''PRAGMA foreign_keys=ON;
CREATE TABLE source_registry(source_id TEXT PRIMARY KEY,dataset_name TEXT NOT NULL,url TEXT NOT NULL,scope_count TEXT,target_semantics TEXT,local_evidence TEXT,license TEXT,readiness TEXT);
CREATE TABLE materials_phases(phase_id TEXT PRIMARY KEY,source_id TEXT NOT NULL REFERENCES source_registry,original_identifier TEXT NOT NULL,formula TEXT,phase_name TEXT,mobile_ion TEXT,material_role TEXT,identity_status TEXT NOT NULL);
CREATE TABLE processing_conditions(processing_id TEXT PRIMARY KEY,source_id TEXT NOT NULL REFERENCES source_registry,original_identifier TEXT NOT NULL,calendered INTEGER CHECK(calendered IN(0,1)),batch_group TEXT,details_json TEXT);
CREATE TABLE record_contexts(context_id TEXT PRIMARY KEY,source_id TEXT NOT NULL REFERENCES source_registry,original_identifier TEXT NOT NULL,phase_id TEXT REFERENCES materials_phases,sample_identifier TEXT,structure_equivalence_group TEXT,processing_id TEXT REFERENCES processing_conditions,resolution_um_json TEXT,units TEXT,method TEXT NOT NULL,quality_status TEXT NOT NULL,uncertainty TEXT,temperature_K REAL CHECK(temperature_K IS NULL OR temperature_K>0),SOC TEXT,source_locator TEXT NOT NULL,metadata_json TEXT NOT NULL);
CREATE TABLE electrode_samples(electrode_id TEXT PRIMARY KEY,context_id TEXT NOT NULL UNIQUE REFERENCES record_contexts,electrolyte_system TEXT NOT NULL,coating_thickness_um REAL,areal_active_loading_mg_cm2 REAL);
CREATE TABLE particle_samples(particle_id TEXT PRIMARY KEY,context_id TEXT NOT NULL UNIQUE REFERENCES record_contexts,electrode_id TEXT REFERENCES electrode_samples,segmentation_id TEXT);
CREATE TABLE grain_records(grain_id TEXT PRIMARY KEY,context_id TEXT NOT NULL UNIQUE REFERENCES record_contexts,particle_id TEXT REFERENCES particle_samples,orientation_convention TEXT,orientation_json TEXT);
CREATE TABLE atomistic_structures(structure_id TEXT PRIMARY KEY,context_id TEXT NOT NULL UNIQUE REFERENCES record_contexts,structure_role TEXT NOT NULL,coordinates_locator TEXT NOT NULL,source_file_sha256 TEXT NOT NULL);
CREATE TABLE migration_paths(path_id TEXT PRIMARY KEY,context_id TEXT NOT NULL UNIQUE REFERENCES record_contexts,parent_structure_id TEXT REFERENCES atomistic_structures,initial_structure_id TEXT REFERENCES atomistic_structures,final_structure_id TEXT REFERENCES atomistic_structures,fidelity TEXT NOT NULL,cathode_status TEXT NOT NULL,eligible_cathode_exploration INTEGER NOT NULL CHECK(eligible_cathode_exploration IN(0,1)));
CREATE TABLE kinetic_networks(network_id TEXT PRIMARY KEY,context_id TEXT NOT NULL UNIQUE REFERENCES record_contexts,material_id TEXT,complete_rates_verified INTEGER NOT NULL CHECK(complete_rates_verified IN(0,1)),qualified_material_transport_target INTEGER NOT NULL CHECK(qualified_material_transport_target IN(0,1)),evidence_locator TEXT);
CREATE TABLE transport_labels(label_id TEXT PRIMARY KEY,context_id TEXT NOT NULL REFERENCES record_contexts,quantity TEXT NOT NULL CHECK(quantity IN('DFT_profile_energy_range','DFT_forward_profile_barrier','DFT_reverse_profile_barrier','BVSE_preconditioner_range','literature_DFT_path_barrier','solid_electrolyte_sigma_reported','directional_hopping_rate','tracer_diffusion','collective_charge_diffusion','chemical_diffusion','particle_effective_diffusion','pore_effective_diffusion','electrode_effective_conductivity')),value REAL NOT NULL CHECK(value>=0),units TEXT NOT NULL,fidelity TEXT NOT NULL,quality_status TEXT NOT NULL,uncertainty TEXT);
CREATE TABLE microstructure_features(feature_record_id TEXT PRIMARY KEY,context_id TEXT NOT NULL REFERENCES record_contexts,feature_name TEXT NOT NULL,value REAL NOT NULL,units TEXT NOT NULL,evidence_class TEXT NOT NULL,definition TEXT NOT NULL);
CREATE TABLE imaging_records(image_id TEXT PRIMARY KEY,context_id TEXT NOT NULL REFERENCES record_contexts,modality TEXT,dimensions_px_json TEXT,local_file TEXT,original_url TEXT NOT NULL,source_file_sha256 TEXT,interpretation TEXT NOT NULL);
CREATE TABLE crosswalk_registry(crosswalk_id TEXT PRIMARY KEY,from_context_id TEXT NOT NULL REFERENCES record_contexts,to_context_id TEXT NOT NULL REFERENCES record_contexts,relationship TEXT NOT NULL,evidence TEXT NOT NULL,merge_training_labels INTEGER NOT NULL CHECK(merge_training_labels=0),paired_feature_use_eligible INTEGER NOT NULL CHECK(paired_feature_use_eligible IN(0,1)),CHECK(paired_feature_use_eligible=0 OR relationship='verified_paired_source_path'));
CREATE INDEX labels_context ON transport_labels(context_id);
CREATE INDEX contexts_source ON record_contexts(source_id);
CREATE INDEX contexts_structure_group ON record_contexts(structure_equivalence_group);
'''

def inspect_sources():
    p=OUT/'sources';rows=[]
    for f in sorted(p.glob('*record.json')):
        a=json.loads(f.read_text());m=a.get('metadata',a)
        for item in a.get('files',[]):
            rows.append(dict(metadata_file=f.name,source_title=m.get('title'),doi=m.get('doi',a.get('doi')),license=clean(m.get('license')),notes=m.get('notes'),file_name=item.get('key',item.get('name')),bytes=item.get('size'),checksum=item.get('checksum',item.get('computed_md5')),download_url=item.get('links',{}).get('self',item.get('download_url')),file_acquired=(p/item.get('key',item.get('name',''))).exists()))
    csv('external_file_inventory.csv',rows)
    # Preserve the source notice, including all obligations, beside the images.
    html=(p/'NLR_terms_original.html').read_text();s=BeautifulSoup(html,'html.parser');text=s.get_text(' ',strip=True);start=text.index('Data and Software');end=text.index('Share Last Updated',start)
    (p/'NLR_complete_data_software_notice.txt').write_text(text[start:end]+'\n')
    ss=BeautifulSoup((p/'NLR_page.html').read_text(),'html.parser');table=ss.find_all('table')[0]
    data=pd.read_html(io.StringIO(str(table)))[0];data.columns=[' '.join(str(x) for x in col) if isinstance(col,tuple) else str(col) for col in data.columns]
    # Fixed positions validated against the original two-header table; retain its original text.
    nl=[]
    for _,r in data.iterrows():
        if str(r.iloc[2]) not in ['1-UNCAL','1-CAL','2-UNCAL','2-CAL','3-UNCAL','3-CAL','4-CAL']:continue
        nl.append(dict(sample=str(r.iloc[2]),calendered=str(r.iloc[1])=='Yes',coating_thickness_um=float(r.iloc[3]),pore_fraction_recipe=float(r.iloc[4])/100,active_fraction_recipe=float(r.iloc[5])/100,CBD_fraction_recipe=float(r.iloc[6])/100,coating_areal_mg_cm2=float(r.iloc[7]),active_areal_mg_cm2=float(r.iloc[8]),active_loading_mAh_cm2=float(r.iloc[9]),voxel_um=.398,chemistry='NMC532',electrolyte_system='liquid-electrolyte composite context; filling state not established by TIFF',source_url=SOURCE_ROWS[16][2]))
    assert len(nl)==7
    csv('NLR_cathode_conditions.csv',nl)
    links=[]
    current_sample=None
    for row in ss.find_all('table')[1].find_all('tr'):
        cells=row.find_all(['td','th']);txt=row.get_text(' ',strip=True)
        match=re.match(r'([1-4]-(?:UNCAL|CAL))\b',txt)
        if match:current_sample=match.group(1)
        if current_sample is None:continue
        for a in row.find_all('a',href=True):
            url=a['href'];url='https://www.nlr.gov'+url if url.startswith('/') else url
            if '.tif' in url.lower():links.append(dict(sample=current_sample,original_url=url,source_label=a.get_text(' ',strip=True),downloaded=(p/unquote(Path(urlsplit(url).path).name)).exists()))
    csv('NLR_image_file_manifest.csv',links)
    # Check ALL frames, with bounded per-frame memory. DPI tags are display metadata,
    # not physical voxel spacing; use source-page calibration .398 um.
    image=[]
    for f in sorted(p.glob('*.tif')):
        with Image.open(f) as im:
            count=Counter();sizes=set()
            for k in range(im.n_frames):
                im.seek(k);a=np.asarray(im);sizes.add(a.shape);u,n=np.unique(a,return_counts=True);count.update(dict(zip(map(int,u),map(int,n))))
            assert len(sizes)==1
            isthree='withcbd' in f.name;expected={0,1,2} if isthree else {0,1};assert set(count)==expected
            image.append(dict(file=f.name,sha256=sha(f),bytes=f.stat().st_size,n_images=im.n_frames,shape_zyx_json=json.dumps([im.n_frames,im.height,im.width]),voxel_um=.398,display_DPI_not_voxel=True,physical_xyz_um_json=json.dumps([im.width*.398,im.height*.398,im.n_frames*.398]),labels_json=json.dumps(count),phase_definition='0:pore;1:AM;2:synthetic CBD' if isthree else '0:pore+CBD;1:AM',all_frames_checked=True,crystallographic_orientation_available=False))
    csv('representative_image_integrity.csv',image)
    # 7z archive: only list members; do not interpret IPF colour images as Euler maps.
    f=p/'EBSD_processed_area2.7z'
    if f.exists():
        assert hashlib.md5(f.read_bytes()).hexdigest()=='591daac15546b9e89ec04db52193b5b2'
        members=subprocess.check_output(['bsdtar','-tf',str(f)],text=True).splitlines()
        assert all(not n.startswith('/') and '..' not in Path(n).parts for n in members)
        (p/'BIL_processed_area2_archive_members.json').write_text(json.dumps(dict(archive=f.name,sha256=sha(f),members=members,indexed_orientation_numeric_files_present=False,interpretation='Band contrast/FSD/IPF rendered images only; no Euler/quaternion/phase-index table present'),indent=2)+'\n')
    return nl,image

class Registry:
    def __init__(self,db):self.db=db;self.data={}
    def add(self,table,**row):self.data.setdefault(table,[]).append({k:clean(v) for k,v in row.items()});return next(iter(row.values()))
    def phase(self,key,source,original,formula=None,mobile=None,role='unverified',identity='source-qualified assertion; not a cross-source phase match',phase_name=None):
        self.add('materials_phases',phase_id=key,source_id=source,original_identifier=original,formula=formula,phase_name=phase_name,mobile_ion=mobile,material_role=role,identity_status=identity);return key
    def ctx(self,key,source,original,phase=None,sample=None,group=None,processing=None,resolution=None,units=None,method='source metadata',quality='metadata_only',uncertainty=None,T=None,SOC=None,locator=None,**meta):
        self.add('record_contexts',context_id=key,source_id=source,original_identifier=str(original),phase_id=phase,sample_identifier=sample,structure_equivalence_group=group,processing_id=processing,resolution_um_json=resolution,units=units,method=method,quality_status=quality,uncertainty=uncertainty,temperature_K=T,SOC=SOC,source_locator=locator or source,metadata_json=meta);return key
    def label(self,key,ctx,quantity,value,units,fidelity,quality,uncertainty=None):
        if pd.notna(value):self.add('transport_labels',label_id=key,context_id=ctx,quantity=quantity,value=float(value),units=units,fidelity=fidelity,quality_status=quality,uncertainty=uncertainty)
    def cross(self,key,left,right,relationship,evidence,merge=0):
        self.add('crosswalk_registry',crosswalk_id=key,from_context_id=left,to_context_id=right,relationship=relationship,evidence=evidence,merge_training_labels=0,paired_feature_use_eligible=merge)
    def save(self):
        tables=[r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        for t in tables:
            cols=[r[1] for r in self.db.execute('PRAGMA table_info('+t+')')];rows=self.data.get(t,[])
            if rows:self.db.executemany('INSERT INTO '+t+'('+','.join(cols)+') VALUES('+','.join('?' for c in cols)+')',[[r.get(c) for c in cols] for r in rows])
            folder=OUT/'tables';folder.mkdir(exist_ok=True);pd.DataFrame(rows,columns=cols).to_csv(folder/(t+'.csv'),index=False)
        self.db.commit()

def build_registry(nlr,images):
    (OUT/'schema.sql').write_text(DDL)
    temp=OUT/'multiscale_registry.build.sqlite';temp.unlink(missing_ok=True);db=sqlite3.connect(temp);db.executescript(DDL);r=Registry(db)
    for row in SOURCE_ROWS:r.add('source_registry',**dict(zip(['source_id','dataset_name','url','scope_count','target_semantics','local_evidence','license','readiness'],row)))
    structures=pd.read_csv(CP21/'LiTraj_Structure_Manifest.csv');paths=pd.read_csv(CP21/'LiTraj_Path_Manifest.csv')
    parentmap={};originalzip=ROOT/'data/raw/litraj_BVEL13k.zip';parentdigest=sha(originalzip)
    for v in structures.to_dict('records'):
        material=v['material_id'];phase=r.phase('LiTraj:'+material,'LiTraj_DFT',material,v['formula'],'Li','mixed ionic material; cathode status unverified',identity='exact archived parent coordinates; phase role remains unverified')
        locator='data/raw/litraj_BVEL13k.zip#BVEL13k/BVEL13k_'+v['official_split']+'.xyz?material_id='+material
        ctx=r.ctx('parent:'+material,'LiTraj_DFT',material,phase,group=v['structure_equivalence_group'],units='angstrom (cell and Cartesian positions)',method='archived MP-derived atomistic structure',quality='coordinate_verified_parent',locator=locator,source_manifest='results/ml/Checkpoint21/Data/LiTraj_Structure_Manifest.csv',structure_fingerprint=v['structure_fingerprint'],composition_group=v['composition_group'])
        sid='structure:'+material;parentmap[material]=sid;r.add('atomistic_structures',structure_id=sid,context_id=ctx,structure_role='MP-derived equilibrium parent; not vacancy-relaxed endpoint',coordinates_locator=locator,source_file_sha256=parentdigest)
    for v in paths.to_dict('records'):
        edge=v['edge_id'];phase='LiTraj:'+v['material_id'];ctx=r.ctx(v['source_record_id'],'LiTraj_DFT',edge,phase,group=v['structure_equivalence_group'],units='eV',method='source nonspin PBE CI-NEB profile',quality='geometry_and_original_range_verified',locator='results/ml/Checkpoint21/Data/sources/nebDFT2k.zip#'+v['DFT_member'],endpoint_geometry_primary_available=v['endpoint_geometry_primary_available'],DFT_minimum_internal=v['DFT_minimum_internal'],initial_member=v['initial_member'],initial_member_sha256=v['initial_member_sha256'],DFT_member_sha256=v['DFT_member_sha256'],image_count=v['DFT_image_count'],T_not_defined_for_static_barrier=True)
        r.add('migration_paths',path_id=ctx,context_id=ctx,parent_structure_id=parentmap[v['material_id']],fidelity='DFT-PBE',cathode_status='unverified',eligible_cathode_exploration=0)
        for quantity,col in [('DFT_profile_energy_range','DFT_original_profile_range_eV'),('DFT_forward_profile_barrier','DFT_forward_eV'),('DFT_reverse_profile_barrier','DFT_reverse_eV')]:r.label(ctx+':'+quantity,ctx,quantity,v[col],'eV','DFT-PBE','original profile-derived; not finite-T free energy')
        bctx=r.ctx('LiTrajBVSEpreconditioner:'+edge,'LiTraj_BVSE_paired',edge,phase,group=v['structure_equivalence_group'],units='eV',method='independent BVSE preconditioner profile',quality='paired_source_geometry_verified',locator='results/ml/Checkpoint21/Data/sources/nebDFT2k.zip#'+v['initial_member'],source_member_sha256=v['initial_member_sha256'])
        r.add('migration_paths',path_id=bctx,context_id=bctx,parent_structure_id=parentmap[v['material_id']],fidelity='BVSE-preconditioner',cathode_status='unverified',eligible_cathode_exploration=0)
        r.label(bctx+':range',bctx,'BVSE_preconditioner_range',v['BVSE_preconditioner_range_eV'],'eV','BVSE','verified original init range; not BVSE122k scalar')
        r.cross('pair:'+edge,ctx,bctx,'verified_paired_source_path','CP21 BVSE_DFT_Path_Crosswalk: species/order/cell/mover/endpoints/periodic-vector and both labels verified',merge=1)
    cath=pd.read_csv(CP21/'Cathode_Physics_Features_v1.csv').set_index('source_record_id',drop=False)
    originals=ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json';original=json.loads(originals.read_text());digest=sha(originals)
    audit=read('results/ml/Checkpoint20B/Data/02_Original619_Record_Audit.csv').set_index('source_record_id')
    leads=read('data/processed/cathode_migration_barrier_leads.csv').set_index('source_record_id')
    for v in original:
        sid='Devi2025:'+str(v['jid']);role=leads.loc[sid,'cathode_role_evidence'] if sid in leads.index else 'outside historical Li/Na leads';accepted=sid in cath.index;ion=audit.loc[sid,'mobile_ion_existing'];group=cath.loc[sid,'conservative_component'] if accepted else None
        phase=r.phase('phase:'+sid,'Devi619',sid,v['formula'],ion,role,phase_name=v.get('sys_name'))
        endpoints={}
        for stage in ['ini','fin']:
            coordinate_units='angstrom' if v['structure_'+stage].get('cartesian') else 'fractional (coordinates); angstrom (lattice)'
            ctx=r.ctx('endpoint:'+sid+':'+stage,'Devi619',sid+':structure_'+stage,phase,group=group,units=coordinate_units,method='original literature-collection endpoint coordinates',quality='strict endpoint gate passed' if bool(audit.loc[sid,'strict_gate_pass']) else 'strict gate not passed; retained for audit',locator=str(originals.relative_to(ROOT))+'#jid='+str(v['jid'])+'/structure_'+stage,source_sha256=digest,independent_endpoint_status=audit.loc[sid,'independent_endpoint_availability'])
            endpoints[stage]=ctx;r.add('atomistic_structures',structure_id=ctx,context_id=ctx,structure_role='source initial endpoint' if stage=='ini' else 'source final endpoint',coordinates_locator=str(originals.relative_to(ROOT))+'#jid='+str(v['jid'])+'/structure_'+stage,source_file_sha256=digest)
        ctx=r.ctx(sid,'Devi619',sid,phase,group=group,units='eV',method='literature-curated DFT-NEB; heterogeneous source protocols',quality='current61_exploratory_cathode' if accepted else 'retained_source_record_not_admitted_to_current61',locator=str(originals.relative_to(ROOT))+'#jid='+str(v['jid']),source_sha256=digest,source_bibtex=v['bibtex'],XC=v['XC'],historical_284_member=sid in leads.index,original_paper_review_required=leads.loc[sid,'original_paper_review_required'] if sid in leads.index else None,strict_endpoint_gate_pass=bool(audit.loc[sid,'strict_gate_pass']))
        r.add('migration_paths',path_id=sid,context_id=ctx,initial_structure_id=endpoints['ini'],final_structure_id=endpoints['fin'],fidelity='literature DFT-NEB',cathode_status=role,eligible_cathode_exploration=int(accepted))
        r.label(sid+':barrier',ctx,'literature_DFT_path_barrier',v['target'],'eV','literature DFT','exploratory current61' if accepted else 'source retained; not admitted to current cathode training')
    for i,v in enumerate(pd.read_csv(CP21/'Cathode_LiTraj_Host_Overlap_v1.csv').to_dict('records')):
        r.cross('hostlead:'+str(i),v['cathode_source_record_id'],'parent:'+v['litraj_material_id'],'host_coordinate_only' if v['coordinate_match'] else 'composition_only_lead',json.dumps(v),merge=0)
    experimental=read('data/processed/experimental_conductivity_quality_audit.csv')
    for i,v in enumerate(experimental.to_dict('records')):
        source={'OBELiX':'OBELiX','CaltechDATA':'Caltech','Laskowski 2023 supplement':'Laskowski'}[v['source_dataset']];key='experimental:'+str(v['record_id']);phase=r.phase('phase:'+key,source,str(v['record_id']),v['formula'],'Li','solid-electrolyte compilation context; original phase verification varies')
        ctx=r.ctx(key,source,str(v['record_id']),phase,group=v.get('within_source_group'),units='S/cm',method='reported ionic conductivity; normalized table lacks per-record measurement protocol',quality=v['quality_stage'],uncertainty=v.get('uncertainty'),locator='data/processed/experimental_conductivity_quality_audit.csv#record_id='+str(v['record_id']),nominal_RT_only=source=='OBELiX',temperature_evidence=v.get('temperature_evidence'),source_reference=v.get('source_reference'),structure_relation=v.get('structure_relation'),verified_structure_training=bool(v['usable_for_structure_supervision']),original_paper_identifier_resolved=bool(v['original_paper_identifier_resolved']))
        # Do not invent an exact 298 K measurement temperature from "room temperature".
        r.label(key+':sigma',ctx,'solid_electrolyte_sigma_reported',v['sigma_S_cm'],'S/cm','experimental literature',v['quality_stage'],v.get('uncertainty'))
    # Geometry-only candidates, never accepted as physical rates or mobility labels.
    pilots=read('results/ml/checkpoint18_cathode_pilot_candidates.csv')
    for v in pilots.to_dict('records'):
        material=v['material_id'];ctx=r.ctx('network:'+material,'CP18',material,phase='LiTraj:'+material if material in parentmap else None,method='geometric candidate network / source-path coverage audit',quality='incomplete kinetic network; zero qualified mobility labels',locator='results/ml/checkpoint18_cathode_pilot_candidates.csv#'+material,**v)
        r.add('kinetic_networks',network_id=ctx,context_id=ctx,material_id=material,complete_rates_verified=0,qualified_material_transport_target=0,evidence_locator='results/ml/checkpoint18_candidate_readiness_summary.json')
    phase=r.phase('phase:NLR:NMC532','B_NLR','Toda NMC532','LiNi0.5Mn0.3Co0.2O2','Li','liquid-electrolyte composite cathode',identity='official library NMC532 designation; no exact atomistic parent correspondence')
    for v in nlr:
        key='NLR:'+v['sample'];proc='processing:'+key;r.add('processing_conditions',processing_id=proc,source_id='B_NLR',original_identifier=v['sample'],calendered=int(v['calendered']),batch_group='NLR:loading-family-'+v['sample'].split('-')[0],details_json=dict(calendering_pressure=None,thermal_route=None,paired_loading_family='source designation; exact same specimen continuity unverified'))
        ctx=r.ctx(key,'B_NLR',v['sample'],phase,sample=v['sample'],processing=proc,resolution=[.398,.398,.398],method='source coating measurements/recipe fractions and X-ray CT',quality='source_metadata_verified; image-derived CBD is reconstructed',locator=SOURCE_ROWS[16][2],SOC_not_recorded=True)
        r.add('electrode_samples',electrode_id=key,context_id=ctx,electrolyte_system=v['electrolyte_system'],coating_thickness_um=v['coating_thickness_um'],areal_active_loading_mg_cm2=v['active_areal_mg_cm2'])
        for name in ['coating_thickness_um','pore_fraction_recipe','active_fraction_recipe','CBD_fraction_recipe','coating_areal_mg_cm2','active_areal_mg_cm2','active_loading_mAh_cm2']:
            units='1' if 'fraction' in name else 'um' if name.endswith('_um') else 'mg/cm2' if 'mg_cm2' in name else 'mAh/cm2';r.add('microstructure_features',feature_record_id=key+':'+name,context_id=ctx,feature_name=name,value=v[name],units=units,evidence_class='recipe-derived' if 'fraction' in name else 'source measured/reported',definition='official NLR materials table; recipe fractions are not direct tomography measurements')
    for v in images:
        f=OUT/'sources'/v['file'];r.add('imaging_records',image_id='NLR:'+v['file'],context_id='NLR:1-UNCAL',modality='segmented X-ray CT with computational CBD' if 'withcbd' in v['file'] else 'binary segmented X-ray CT',dimensions_px_json=v['shape_zyx_json'],local_file=str(f.relative_to(ROOT)),original_url='https://www.nlr.gov/media/docs/libraries/tsdc/caebat/'+v['file'],source_file_sha256=v['sha256'],interpretation=v['phase_definition']+'; shape uses z,y,x while source physical dimensions use x,y,z; crops not registered')
    catalog=json.loads((OUT/'sources/BIL_catalog_original.json').read_text());selected=[v for v in catalog if v['scanID'] in [5,6,11,12,14,47,94,98]];samples={}
    for v in selected:
        sample='BIL:sample:'+str(v['sampleID'])
        if sample not in samples:
            phase=r.phase('phase:'+sample,'C_BIL',sample,v['chemistry'],'Li','cathode catalogue assertion',phase_name=v['sampleName']);ctx=r.ctx(sample,'C_BIL',v['sampleID'],phase,sample=str(v['sampleID']),method='official catalogue sample metadata',quality='catalogue specimen namespace retained; physical registration not verified',locator='sources/BIL_catalog_original.json#sampleID='+str(v['sampleID']))
            r.add('electrode_samples',electrode_id=sample,context_id=ctx,electrolyte_system='not established for this specimen by catalogue');samples[sample]=phase
        ctx=r.ctx('BIL:scan:'+str(v['scanID']),'C_BIL',v['scanID'],samples[sample],sample=str(v['sampleID']),resolution=v['pixelSize_µm'],method=v['scanModality'],quality='catalogue metadata only; per-record files verified selectively',locator='sources/BIL_catalog_original.json#scanID='+str(v['scanID']),instrument=v['instrument'],description=v['sampleDescription'],original_zenodo_links=v['zenodoLinks'],catalogue_license_literal=v['licence'])
        r.add('imaging_records',image_id=ctx,context_id=ctx,modality=v['scanModality'],dimensions_px_json=v['dataDimensions_px'],original_url='https://batteryimaginglibrary.com/',interpretation='source sampleID links modalities as a catalogue assertion, not voxel registration or exact atomic structure')
        r.cross('sample-scan:'+str(v['scanID']),sample,ctx,'same_catalogue_sample','official BIL sampleID namespace',0)
    r.save();assert not db.execute('PRAGMA foreign_key_check').fetchall();tables=[x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table'")];counts={t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in tables};db.close();temp.replace(OUT/'multiscale_registry.sqlite')
    csv('sample_material_crosswalk.csv',r.data['crosswalk_registry'])
    csv('BIL_scan_inventory.csv',[{**{k:clean(v) for k,v in x.items()},'selected_for_normalized_registry':x['scanID'] in [5,6,11,12,14,47,94,98]} for x in catalog])
    return counts,paths,structures,cath,experimental

def registries(paths,structures,cath,exp):
    feature=pd.read_csv(CP21/'Feature_Registry_v3.csv');feature['reuse_class']='existing and reusable';feature['reuse_limit']='requires exact input stage/geometry in original registry; midpoint is not a transition state; no microstructure claimed';feature['registry_source']='results/ml/Checkpoint21/Data/Feature_Registry_v3.csv';csv('feature_availability_registry.csv',feature.to_dict('records'))
    fields=[
      ('grain_size_distribution','grain','um','requires image processing','grain-resolved segmentation and physical calibration','A or C; A actual files unavailable, C indexing needed','segmentation and resolution dependence'),
      ('grain_aspect_ratio','grain','1','requires image processing','grain labels','A virtual geometry or indexed C','shape-axis orientation is not a lattice axis'),
      ('crystallographic_orientation','grain','quaternion or Euler radians','available in source data but not yet extracted','indexed EBSD with phase, symmetry, detector/scan/reference convention','C raw patterns; E_EBSDstrain format verification needed','IPF colour images do not supply a unique numeric orientation'),
      ('GB_misorientation','grain','rad','requires image processing','indexed neighboring grains and crystal symmetry','C after indexing/registration','crystal symmetry and reference frame essential'),
      ('GB_area_connectivity','grain','um2;1','requires image processing','registered 3D grain segmentation','C3D or A morphology (no lattice misorientation)','2D boundaries are not 3D areas'),
      ('GB_mobility','grain','m2/s','requires additional simulation','chemistry/SOC/GB character and validated GB transport mechanism','none presently verified','bulk hop barriers do not determine GB mobility'),
      ('particle_size_shape','particle','um;1','requires image processing','calibrated particle segmentation','B representative CT; E_UCL4D; A if restored','CBD/pores and subvoxel grains unresolved'),
      ('radial_morphological_orientation','particle','rad','requires image processing','grain shape axes relative to particle center','A after acquisition','not crystallographic texture'),
      ('internal_crack_fraction','particle','1','requires image processing','registered pristine/charged scans and segmentation','E_UCL4D metadata verified','changes below voxel resolution censored; distinguish preparation artifacts'),
      ('phase_distribution_SOC','particle','1; SOC','unavailable or unsupported','co-registered chemically indexed images at known SOC','potential BIL diffraction modalities; not verified for selected volumes','absorption-CT contrast is not phase/SOC identification'),
      ('coating_thickness','electrode','um','existing and reusable','NLR source materials table','B seven conditions','sample coating thickness differs from downloaded crop depth'),
      ('active_areal_loading','electrode','mg/cm2','existing and reusable','NLR source materials table','B seven conditions','loading is not transport coefficient'),
      ('recipe_porosity_AM_CBD','electrode','1','existing and reusable','NLR source recipe and thickness','B seven conditions','recipe-derived, not independently imaged three-phase fraction'),
      ('image_porosity','electrode','1','requires image processing','segmented crop with true pore/CBD distinction','B simulated 3-phase variant','binary label0 includes CBD; reconstructed-CBD uncertainty retained'),
      ('pore_size_connectivity_bottleneck','electrode','um;1','requires image processing','3D pore segmentation and boundary definition','B representative 3-phase crop','398nm voxel limits; synthetic CBD model changes pathways'),
      ('CBD_distribution','electrode','1','existing but requiring correction','source reconstruction parameter omega and ROI','B numerical CBD variants','correct interpretation from directly observed to computational reconstruction'),
      ('calendering','electrode','boolean','existing and reusable','NLR source designation','B seven conditions / four loading families','pressure/speed/temperature absent; not seven independent chemistries'),
      ('pore_tortuosity_factor','electrode','1','requires additional simulation','pore-phase boundary conditions and intrinsic D convention','B; D after acquisition','not streamline path-length ratio; do not assume Bruggeman identity'),
      ('pore_effective_diffusivity','electrode','m2/s','requires additional simulation','registered pore geometry, intrinsic pore D,T,BC','B; D reported but no cases obtained','pore random walkers do not measure solid-particle Li diffusion'),
      ('particle_effective_diffusivity_tensor','particle','m2/s','requires additional simulation','solid D tensor,SOC,orientation,GB/cracks,surface BC','no fully parameterized current source','geometry-only orientation averaging is insufficient'),
      ('electrode_effective_ionic_conductivity','electrode','S/m','requires additional simulation','electrolyte conductivity,T,saturation,CBD permeability/interface model','B geometry with independent electrolyte metadata required','not direct cathode bulk conductivity'),
      ('solid_state_composite_contacts','electrode','um2;1','unavailable or unsupported','AM/SSE/contact segmentation,chemistry,stack pressure','none verified in selected sources','liquid pore libraries cannot be relabeled as solid electrolyte composites'),
    ]
    micro=csv('microstructure_feature_registry.csv',fields,['feature','scale','units','reuse_class','required_inputs','source_coverage','limitation'])
    cover=[
     ('LiTraj_DFT',1681,867,'atomic','Li','DFT profile range','yes','none','no','no','static barrier; no T','not experimental SOC','ready_source_domain'),
     ('Devi619_current61',61,23,'atomic','Li/Na','literature DFT barrier','endpoints; heterogeneous source protocols','none','no','no','paper-specific','vacancy/composition only','exploratory_only'),
     ('OBELiX_training',449,None,'pellet/bulk','Li','nominal RT conductivity','159 verified structure pairs','not recorded','not recorded','not recorded','nominal RT only','not cathode SOC','control_domain_only'),
     ('Caltech_Laskowski',457,None,'pellet/bulk','Li (verify originals)','reported conductivity','not verified','not recorded','not recorded','not recorded','requires source review','not cathode SOC','requires_verification'),
     ('CP18_candidates',7,7,'atomic network','Li','zero qualified transport labels','yes for candidate tooling','none','no','no','not a real transport campaign','one-vacancy/source contexts','simulation_required'),
     ('GITT_EIS',2953381,1,'electrode electrochemistry','Li','raw voltage/current/time; no validated D','no','not linked','no','cell metadata only','25C nominal / measured T columns','mapping requires review','preprocessing_required'),
     ('A_NMC811',0,None,'grain/particle','Li','no transport labels','no exact atomic link','virtual grain geometry advertised','no verified public lattice orientation','not verified','not reported','not reported','source_verification_required'),
     ('B_NLR',7,1,'electrode','Li','geometry only in acquired files','no','2 representative segmented crops','none','calendering and loading only','not in image metadata','not established','preprocessing_then_simulation'),
     ('C_BIL',128,None,'multi-scale imaging catalogue','varies; selected cathodes Li','imaging; no linked transport labels','no atomic correspondence','raw3DEBSD metadata;2D rendered images obtained','indexing required; no numeric orientation map acquired','catalogue context only','record-specific','pristine for scan98','preprocessing_required'),
     ('D_LCO1200',0,None,'synthetic electrode','Li','reported pore effective diffusion/tortuosity','no','1200 reported;0 acquired','none established','generator parameters reported, files unverified','definition not verified','not solid SOC transport','source_verification_required'),
     ('E_UCL4D',0,1,'particle/electrode imaging','Li','cracking/geometry','no','2 registered-state source stacks listed; not acquired','none established','pristine/charged metadata','not normalized','voltage-to-SOC requires protocol','selective_acquisition_required'),
     ('E_EBSDstrain',0,None,'grain/particle with electrochemistry','Li','strain and electrochemical source data','no','EBSD ZIP listed; not acquired','raw/indexed format not yet verified','cycling states in paper','30C electrochemistry in paper','paper-specific','selective_acquisition_required'),
    ]
    csv('dataset_coverage_matrix.csv',cover,['dataset','local_inventory_count','independence_reference_count','scale','mobile_ion','target','atomic_identity','microstructure','lattice_orientation','processing','temperature','SOC','readiness'])
    quality=[]
    for src,d in exp.groupby('source_dataset'):
        quality.append(dict(dataset=src,n_rows=len(d),positive_sigma=int((d.sigma_S_cm>0).sum()),method_present=int(d.measurement_method_recorded.sum()),uncertainty_present=int(d.measurement_uncertainty_recorded.sum()),original_paper_identifier_resolved=int(d.original_paper_identifier_resolved.sum()),verified_structure_training=int(d.usable_for_structure_supervision.sum()),exact_temperature_K_present=0,matched_cathode_microstructure=0,quality='control_only' if src=='OBELiX' else 'provisional_not_training'))
    csv('missingness_quality_audit.csv',quality)
    groups=[]
    for field in ['connected_group','source_paper_group','verified_framework_group','conservative_component']:
        for name,d in cath.groupby(field):groups.append(dict(population='cathode61',grouping=field,group=name,paths=len(d),Li=int((d.mobile_ion=='Li').sum()),Na=int((d.mobile_ion=='Na').sum()),role='descriptive blocking audit; no new split or training'))
    for name,d in paths.groupby('structure_equivalence_group'):groups.append(dict(population='LiTraj1681',grouping='structure_equivalence_group',group=name,paths=len(d),Li=len(d),Na=0,role='keep same parent/equivalent structures and paired BVSE together'))
    csv('validation_group_membership_summary.csv',groups)
    proposal=[
      ('unseen composition','LiTraj composition_group / cathode composition_family_group','group all paths,fidelities and equivalent structures; then block composition','LiTraj source protocol and Li-only domain; cathode chemical diversity limited'),
      ('unseen crystal framework','LiTraj826 coordinate groups; cathode23 verified framework groups','union equivalent structure,source-paper and known related phase dependencies','cathode strict union yields4 conservative components; tiny effective sample size'),
      ('unseen particle architecture','physical particle + parent electrode/specimen + registered time series','hold entire specimen out; synthetic descendants share root/template/generator seed family','no acquired individually indexed particle dataset or particle D labels'),
      ('unseen electrode sample','sample volume + all crops/reconstructions/modalities','hold original electrode/loading family out; no random patches','NLR7 conditions but1chemistry,4loading families; exact paired-specimen continuity unverified'),
      ('unseen processing','paired loading family + calendering/SOC/cycle campaign','leave processing regime out with independent specimens; reserve labels before fitting','NLRpressure/speed/thermal route absent; processing confounded with porosity'),
      ('unseen source','original publication / facility / imaging pipeline','leave source study out; all repeated phases/specimens blocked jointly','new source differences in resolution,label method and fidelity must be reported'),
      ('BVSE/DFT transfer','verified parent and equivalent coordinate group','fit preprocessing and select transfer source only within training groups','14525 source inputs on867known parents not14525 independent materials'),
    ]
    csv('validation_group_proposal.csv',proposal,['generalization_goal','group_basis','split_requirement','current_limit'])
    classes=[('Q1_source_verified','original bytes/checksum,source identity/units/method verified','does not certify phase/specimen linkage or model readiness'),('Q2_link_verified','Q1 plus exact source specimen/coordinate/path correspondence as appropriate','never awarded from formula or title similarity'),('Q3_target_ready','Q2 plus target definition,T/SOC/carrier basis,protocol and required uncertainty/context','none of new imaging sources has a complete atomic-to-electrode transport tuple'),('P_preprocessing','source accessible but indexing/registration/segmentation needed','rendered images alone cannot replace indexed orientation arrays'),('V_verification','source/phase/license/download or protocol unresolved','retain as lead,do not silently admit'),('S_simulation','geometry or incomplete rates exist but physical target missing','zero labels until independently validated calculation exists'),('O_out_of_domain','valid observations for another system/quantity','OBELiX conductivity is not cathode conductivity')]
    csv('quality_classification.csv',classes,['quality_class','evidence_requirement','caveat'])
    quantities=[
      ('DFT_profile_energy_range','eV','max(E_images)-min(E_images)','static source path; not universally max(E)-E_initial','no direct conversion to a rate or conductivity'),
      ('directional_hopping_rate','1/s','directional equilibrium-to-saddle rate at T','matched state energies/free energies,prefactors,mechanism,detailed balance','single hop not a material diffusivity'),
      ('tracer_diffusion','m2/s','single-particle long-time displacement statistic','carrier basis,dimensionality,T,SOC and finite-time limits','not collective charge diffusion without correlation evidence'),
      ('collective_charge_diffusion','m2/s','collective charge-current displacement statistic','complete physically parameterized process and matching carrier normalization','not chemical diffusion without thermodynamic/ambipolar evidence'),
      ('chemical_diffusion','m2/s','chemical-potential-driven concentration relaxation','phase,SOC,T,thermodynamic factor,electronic/ambipolar conditions and method','GITT fits do not directly give charge mobility'),
      ('particle_effective_diffusion','m2/s','defined solid-particle homogenized transport coefficient/tensor','solid anisotropy,grain orientations,boundaries,cracks,SOC and BC','cannot infer from pore random walks'),
      ('pore_effective_diffusion','m2/s','effective diffusion through selected pore-phase domain','intrinsic pore diffusion,saturation,porosity,CBD permeability and BC','not solid-particle Li diffusion'),
      ('electrode_effective_conductivity','S/m','effective ionic response of a defined composite and direction','electrolyte system,T,saturation,phase conductivities,contacts and BC','not electronic conduction; solid-state contacts differ from liquid pores'),
      ('solid_electrolyte_sigma_reported','S/cm','source-reported nominal RT electrolyte conductivity','per-record measurement protocol/T/phase usually missing locally','S/cm to S/m factor100; does not change physical domain'),
    ]
    csv('transport_quantity_registry.csv',quantities,['quantity','units','definition','required_context','prohibited_shortcut'])
    quality_findings=[
      ('LiTraj IDs',867-826,'excess literal IDs relative to coordinate blocking groups','group all equivalent parents; not a count of 41 independently proven duplicate phases'),
      ('LiTraj target semantics',int(paths.DFT_minimum_internal.sum()),'internal minimum below both endpoints in archived profiles','preserve range labels; use independently justified directional rates for KMC'),
      ('BVSE source inputs',14525,'all source frames verified on known parents,none complete optimized paths','reuse source representation only; do not invent optimized trajectory labels'),
      ('BVSE scalar substitution',len(paths),'paired preconditioner differs from separate BVSE122k em at1e-8 eV','retain separate source/protocol fields'),
      ('Cathode independence',cath.conservative_component.nunique(),'strict dependency components for61paths','adding paths to same component does not add independent chemistries'),
      ('Experimental protocol missing',len(exp),'0 normalized rows record measurement method or uncertainty','review original papers; missing uncertainty is not zero uncertainty'),
      ('Repeated nominal OBELiX phases',45,'45 formula/spacegroup nominal groups;16 exceed1dex and6 exceed2dex','possible protocol/processing/phase differences,not automatically inconsistent measurements'),
      ('Partial occupancy structure rows',126,'126 structured-training rows flagged partial occupancy in prior audit','reuse occupancy-aware handling; no rounding into ordered atomic phases'),
      ('NLR resolution',398,'nm isotropic physical voxel spacing; TIFF72dpi is display metadata','do not calibrate using DPI or claim subvoxel CBD directly observed'),
      ('NLR sample independence',4,'four loading-designation families;7conditions,onechemistry','cal/uncal partners and variants grouped conservatively'),
      ('BIL namespace',14,'gallery scan14=3D EDS;Zenodo dataset14=EBSD slice14 in scan98','use source namespace and sampleID,not ambiguous integers'),
      ('BIL processed representative',6,'area2 archive lists six rendered image files,no numeric Euler/quaternion maps','not ready for quantitative lattice orientation/misorientation'),
      ('Full cross-scale samples',0,'no exact atomic-to-imaged-particle-to-electrode transport tuple verified','keep phase assertions source-qualified; plan explicit bridge experiments/simulations'),
      ('Historical empty file',1,'CP20B/XGBoost/format_history_v1/fit_warnings.csv is empty','parse-error entry is an empty warning log,not corrupted scientific data'),
    ]
    csv('quality_findings.csv',quality_findings,['topic','count_or_value','evidence','handling'])
    parquet=[]
    import pyarrow.parquet as pq
    for path in sorted((ROOT/'data/raw').rglob('*.parquet')):
        f=pq.ParquetFile(path);parquet.append(dict(path=str(path.relative_to(ROOT)),rows=f.metadata.num_rows,top_level_fields_json=json.dumps(f.schema_arrow.names),sha256=sha(path),role='raw electrochemical response; no validated diffusion labels' if 'experimental_cathode_transport' in str(path) else 'historical electrolyte/control metadata; not new independent cathode labels'))
    csv('existing_parquet_inventory.csv',parquet)
    inv=pd.read_csv(OUT/'repository_csv_inventory.csv');dups=[]
    for digest,d in inv.groupby('sha256'):
        if len(d)>1:dups.append(dict(sha256=digest,copies=len(d),paths_json=json.dumps(d.path.tolist()),interpretation='identical file bytes; copied outputs are not independent observations'))
    csv('duplicate_file_groups.csv',dups,['sha256','copies','paths_json','interpretation'])
    summary=dict(LiTraj_paths=len(paths),LiTraj_material_ids=len(structures),LiTraj_coordinate_groups=structures.structure_equivalence_group.nunique(),DFT_internal_minimum=int(paths.DFT_minimum_internal.sum()),BVSE122k_paired_substitution_differences=int((abs(paths.BVSE_dataset_range_eV-paths.BVSE_preconditioner_range_eV)>1e-8).sum()),current_cathode_paths=len(cath),cathode_ions=cath.mobile_ion.value_counts().to_dict(),cathode_frameworks=cath.verified_framework_group.nunique(),cathode_historical_groups=cath.connected_group.nunique(),cathode_papers=cath.source_paper_group.nunique(),cathode_strict_components=cath.conservative_component.nunique(),experimental_inventory=len(exp),experimental_verified_structure_training=int(exp.usable_for_structure_supervision.sum()),new_verified_atomic_to_microstructure_links=0,new_material_mobility_targets=0,trained_models=0,new_simulations=0,notes='Counts refer to source-qualified registries,not independent cathode training examples; no source counts are summed as one ML population.')
    return summary

def main():
    verify();nlr,images=inspect_sources();counts,paths,structures,cath,exp=build_registry(nlr,images);summary=registries(paths,structures,cath,exp);summary['relational_table_counts']=counts
    (OUT/'audit_summary.json').write_text(json.dumps(summary,indent=2,default=clean)+'\n');event('relational_audit_built',**summary);verify();print(json.dumps(summary,indent=2,default=clean))
if __name__=='__main__':main()
