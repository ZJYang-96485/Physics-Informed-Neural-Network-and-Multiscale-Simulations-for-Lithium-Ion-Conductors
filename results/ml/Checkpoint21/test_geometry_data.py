"""Scientific gate before fitting CP21 models."""
from pathlib import Path
from itertools import product
import sys,json,time,traceback,copy
import numpy as np
import pandas as pd
from pymatgen.core import Structure
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(OUT/'XGBoost')]
from preflight import initialize,verify,log
from edge_features import point_voronoi,rips_summaries,edge_features,segment_clearance
from src.transport.checkpoint18_geometry import certified_image_search
from src.transport.checkpoint18_descriptors import periodic_voronoi_volumes

def main():
    initialize();started=time.monotonic();folder=OUT/'Tests';folder.mkdir(exist_ok=True);results=[]
    def test(name,fn):
        try:details=fn();results.append(dict(test=name,passed=True,details=details))
        except Exception as error:results.append(dict(test=name,passed=False,error=str(error),traceback=traceback.format_exc()))
    def mic():
        cell=np.array([[4.,0,0],[3.9,.7,0],[.2,.1,5.]]);images=np.array(list(product(range(-9,10),repeat=3)));maximum=0.
        for delta in np.random.default_rng(2101).uniform(-1,1,(50,3)):
            v,_=certified_image_search(cell,delta);reference=np.linalg.norm((delta+images)@cell,axis=1).min();maximum=max(maximum,abs(np.linalg.norm(v)-reference))
        assert maximum<1e-12;return dict(random_triclinic_displacements=50,max_error_A=maximum)
    test('triclinic_MIC_independent_large_image_reference',mic)
    s=Structure(np.eye(3)*4,['Li','O'],[[0,0,0],[.5,.5,.5]])
    def voro():
        values=[]
        for i in range(2):
            host=[j for j in range(2) if j!=i];v,faces,proof=point_voronoi(s.lattice.matrix,s.cart_coords[host],[s[j].specie.Z for j in host],s.cart_coords[i],s[i].specie.Z);values.append(v)
            assert np.isclose(v,32,atol=1e-9) and proof['sphere_radius_A']>2*proof['maximum_vertex_radius_A'];assert np.isclose(sum(f['solid_angle'] for f in faces),4*np.pi)
        independent,certificate=periodic_voronoi_volumes(s);assert np.allclose(independent,values,atol=1e-9);assert np.isclose(sum(values),s.volume)
        return dict(analytic_volume_A3=32,independent_partition_agreement=True)
    test('point_Voronoi_volume_completeness_and_solid_angle_closure',voro)
    def topology():
        square=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0]]);h=rips_summaries(square);assert h['H1_positive_intervals']==1 and np.isclose(h['H1_persistence_max_A'],np.sqrt(2)-1);assert np.isclose(h['H0_death_sum_A'],3)
        q,_=np.linalg.qr(np.random.default_rng(2101).normal(size=(3,3)));permuted=(square[[2,0,3,1]]+[.13,-.17,.31])@q;other=rips_summaries(permuted)
        assert all(np.isclose(h[k],other[k],atol=1e-10) for k in h);assert rips_summaries(np.array([[0,0,0],[1,0,0],[2,0,0]]))['H1_positive_intervals']==0
        return dict(square_H1_persistence=float(np.sqrt(2)-1),permutation_rotation_translation_invariant=True)
    test('finite_Rips_H0_H1_analytic_and_invariance',topology)
    records=json.loads((OUT/'Data/independent_endpoint_inputs_v1.json').read_text())['records'];row=min(records,key=lambda x:len(x['initial']['elements']));a=Structure(row['initial']['lattice_mat'],row['initial']['elements'],row['initial']['coords']);b=Structure(row['final']['lattice_mat'],row['final']['elements'],row['final']['coords']);mover=int(row['mover_index']);vector=np.array(row['specified_edge_vector_A']);base,_=edge_features(a,b,mover,vector)
    def compare(label,aa,bb,mm,v):
        values,_=edge_features(aa,bb,mm,v);assert set(values)==set(base)
        differences=[abs(values[k]-base[k]) for k in base if np.isfinite(base[k]) and np.isfinite(values[k])]
        assert all(np.isclose(base[k],values[k],atol=1e-6,rtol=1e-6,equal_nan=True) for k in base);return dict(maximum_feature_difference=float(max(differences)),source=row['source_record_id'])
    def permutation():
        order=np.random.default_rng(2101).permutation(len(a));aa=Structure(a.lattice,[a.species[i] for i in order],a.frac_coords[order]);bb=Structure(b.lattice,[b.species[i] for i in order],b.frac_coords[order]);return compare('permutation',aa,bb,int(np.where(order==mover)[0][0]),vector)
    test('edge_features_atom_permutation_and_mobile_tracking',permutation)
    def rigid():
        q,_=np.linalg.qr(np.random.default_rng(2101).normal(size=(3,3)));aa=Structure(a.lattice.matrix@q,a.species,a.frac_coords+[.13,-.17,.31]);bb=Structure(b.lattice.matrix@q,b.species,b.frac_coords+[.13,-.17,.31]);return compare('rigid',aa,bb,mover,vector@q)
    test('edge_features_rigid_rotation_and_translation',rigid)
    def images():
        shift=np.random.default_rng(2101).integers(-2,3,(len(a),3));aa=Structure(a.lattice,a.species,a.frac_coords+shift);bb=Structure(b.lattice,b.species,b.frac_coords+shift);return compare('images',aa,bb,mover,vector)
    test('edge_features_independent_periodic_representatives',images)
    def certificates():
        rows=pd.read_csv(OUT/'Data/Geometry_Certificates_v1.csv');sites=0
        for r in rows.itertuples():
            proof=json.loads(r.proof);assert not proof['actual_target_images_used']
            for key in ['initial','final','midpoint']:
                if key in proof['certificates']:
                    x=proof['certificates'][key];assert x['certified_sphere_complete'] and x['certified_voronoi_complete'];assert x['sphere_radius_A']>2*x['maximum_vertex_radius_A'];sites+=1
        return dict(paths=len(rows),certified_point_cells=sites)
    test('all_generated_periodic_geometry_certificates',certificates)
    def cutoffs():
        checked=0
        for filename in ['LiTraj_Physics_Features_v1.csv','Cathode_Physics_Features_v1.csv']:
            frame=pd.read_csv(OUT/'Data'/filename)
            for point in ['initial','final','midpoint']:
                names=[f'e21_{point}_anion_proxy_CN_{c}' for c in ['2p5','3p0','3p5']]
                part=frame[names].dropna();assert (part[names[0]]<=part[names[1]]).all() and (part[names[1]]<=part[names[2]]).all();checked+=len(part)
        return dict(site_rows_checked=checked,cutoff_sensitivity_preserved=True)
    test('coordination_cutoff_monotonicity_all_available_sites',cutoffs)
    def pairs():
        m=pd.read_csv(OUT/'Data/BVSE_DFT_Path_Crosswalk.csv');assert len(m)==1681 and m.exact_pair_training_eligible.all();assert m.BVSE_label_range_verified.all() and m.DFT_label_range_verified.all();assert (m.source_endpoint_coordinate_max_error_A<1e-5).all();return dict(verified_pairs=1681,alternate_BVSE_dataset_labels_not_substituted=True)
    test('verified_BVSE_preconditioner_DFT_pairing',pairs)
    def forbidden():
        try:edge_features(row['initial']|dict(target=.7),row['final'],0,vector)
        except ValueError:pass
        else:raise AssertionError('Target field accepted')
        try:edge_features(row['initial'],row['final'],True,vector)
        except ValueError:pass
        else:raise AssertionError('Boolean mover accepted')
        return dict(target_field_and_invalid_mover_rejected=True)
    test('feature_input_contract_rejects_target_and_boolean_mover',forbidden)
    report=dict(status='passed' if all(x['passed'] for x in results) else 'failed',tests=results,passed=sum(x['passed'] for x in results),failed=sum(not x['passed'] for x in results),seconds=time.monotonic()-started)
    (folder/'geometry_data_tests_v1.json').write_text(json.dumps(report,indent=2)+'\n');log('geometry_data_gate',command=' '.join(sys.argv),status=report['status'],passed=report['passed'],failed=report['failed']);verify();print(json.dumps({k:v for k,v in report.items() if k!='tests'},indent=2))
    if report['failed']:raise SystemExit(1)

if __name__=='__main__':main()
