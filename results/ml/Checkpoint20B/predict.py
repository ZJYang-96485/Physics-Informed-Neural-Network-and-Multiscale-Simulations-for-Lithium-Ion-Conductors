"""Independent known-path endpoint-conditioned inference; no automatic screening."""
from pathlib import Path
from collections import Counter
import argparse,json,sys,subprocess,tempfile
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(ROOT/'results/ml/Checkpoint20A/XGBoost')]
from src.models.checkpoint19_geometry import as_structure,shortest_image_audit
from checkpoint20a_features import endpoint_features
from learning import predict_export
from train_hybrid import transform_from_state

def validate_request(request):
    forbidden={'target','migration_barrier_eV','energy_total_eV','forces','forces_eV_per_angstrom','highest_energy_image_index','NEB_images','neb_images'}
    def scan(x):
        if isinstance(x,dict):
            if set(x)&forbidden:raise ValueError('Target/path-output information prohibited in request')
            for v in x.values():scan(v)
        elif isinstance(x,list):
            for v in x:scan(v)
    scan(request)
    if request.get('final_endpoint_independently_available') is not True:raise ValueError('Independently available final endpoint must be declared')
    if request.get('lattice_units')!='angstrom':raise ValueError('Explicit lattice_units=angstrom required')
    m=request.get('mover_index')
    if isinstance(m,bool) or not isinstance(m,int):raise ValueError('Explicit integer mover_index required')
    a,b=as_structure(request['initial']),as_structure(request['final'])
    if a.species!=b.species or not 0<=m<len(a):raise ValueError('Endpoint atom mapping invalid')
    if a[m].specie.symbol not in {'Li','Na'} or request.get('mobile_ion')!=a[m].specie.symbol:raise ValueError('Validated Li/Na mobile identity required')
    for s in [a,b]:
        if not np.isfinite(s.lattice.matrix).all() or not np.isfinite(s.frac_coords).all() or abs(np.linalg.det(s.lattice.matrix))<1e-8:raise ValueError('Invalid endpoint geometry')
        d=s.distance_matrix;np.fill_diagonal(d,np.inf)
        if d.min()<1e-6:raise ValueError('Coincident endpoint atoms')
    return a,b,m

def physical_features(a,b,mover):
    values,certificate=endpoint_features(a,b,mover);ion=a[mover].specie.symbol;counts=Counter(x.specie.symbol for x in a);host=[x.specie.Z for x in a if x.specie.symbol!=ion]
    values.update(feat_mobile_ion_Na=float(ion=='Na'),robust_hop_length_A=certificate['shortest_distance_initial_cell_A'],feat_mobile_ion_density_1e22_cm3=100*counts[ion]/a.volume,
      feat_volume_per_atom_A3=a.volume/len(a),cp19_host_Z_mean=float(np.mean(host)),cp19_host_Z_std=float(np.std(host)),
      cp19_initial_radial_distortion=values['x20_initial_radial_distortion'],cp19_initial_anion_q4=values['x20_initial_Q4'],cp19_initial_point_voronoi_A3=values['x20_initial_voronoi_A3'],
      **{f'feat_host_fraction_{x}':counts.get(x,0)/len(host) for x in ['O','F','P']})
    return pd.DataFrame([values]),certificate

def checked_tabular(frame,folder,stem):
    state=json.loads((folder/(stem+'.state.json')).read_text());names=state['names']
    if any(n not in frame or not np.isfinite(float(frame[n].iloc[0])) for n in names):raise ValueError('Required inference feature missing/nonfinite; no silent candidate imputation')
    return float(predict_export(frame,folder,stem)[0])

def endpoint_embedding(request):
    encoder=OUT/'IonPath_ALIGNN';runtime=OUT/'inference_runtime';runtime.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=runtime) as temporary:
        folder=Path(temporary);path=folder/'request.json';output=folder/'features.npz'
        structures=[dict(key=name,structure=request[name],mover_index=request['mover_index']) for name in ['initial','final']]
        path.write_text(json.dumps(dict(structures=structures)))
        subprocess.run([str(encoder/'.venv/bin/python'),str(encoder/'encoder.py'),'--input',str(path),'--output',str(output)],check=True,capture_output=True,text=True)
        data=np.load(output);gi,gf=data['initial::global'],data['final::global'];li,lf=data['initial::local'],data['final::local']
        return np.concatenate([(gi+gf)/2,gf-gi,(li+lf)/2,lf-li])[None,:]

def predict(request,mode='all'):
    if mode not in {'xgboost','neural','hybrid','ensemble','all'}:raise ValueError('Unknown prediction mode')
    a,b,mover=validate_request(request);result=dict(target='reported known-path DFT migration barrier',units='eV',status='exploratory_not_promoted',predictions={},flags=[],uncertainty_calibrated=False)
    physical=None
    if mode in {'xgboost','hybrid','ensemble','all'}:
        physical,geometry=physical_features(a,b,mover)
        if not geometry['path_geometry_primary_eligible']:result['flags'].append('Endpoint scalar comparison only; no verified common-cell interpolated path')
        if mode in {'xgboost','all'}:result['predictions']['XGBoost_X1']=checked_tabular(physical,OUT/'XGBoost/models','exploratory_xgb_v1')
        training=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv');names=json.loads((OUT/'XGBoost/models/exploratory_xgb_v1.state.json').read_text())['names']
        outside=[n for n in names if float(physical[n].iloc[0])<training[n].min()-1e-8 or float(physical[n].iloc[0])>training[n].max()+1e-8]
        if outside:result['flags'].append('Outside training feature ranges: '+', '.join(outside))
    if mode in {'neural','hybrid','ensemble','all'}:
        models=OUT/'Hybrid/models';state=json.loads((models/'frozen_mpt_probe_v1.json').read_text());z=endpoint_embedding(request);pc=transform_from_state(z,state['transform'])
        neural=float((pc@np.asarray(state['coef'])+state['intercept'])[0])
        if mode in {'neural','all','ensemble'}:result['predictions']['MPT_frozen_probe']=neural
        if mode in {'hybrid','all'}:
            frame=physical.copy()
            for j,name in enumerate(state['PC_names']):frame[name]=pc[:,j]
            result['predictions']['Hybrid_XGB']=checked_tabular(frame,models,'hybrid_v1')
        if mode in {'ensemble','all'}:
            component=checked_tabular(physical,models,'physical_v1');alpha=state['alpha_neural'];result['predictions']['Ensemble_fixed_X2_MPT']=(1-alpha)*component+alpha*neural
            result.update(alpha_neural=alpha,ensemble_physical_component='fixed X2, distinct from standalone all-B-selected X1',disagreement_eV=abs(component-neural))
    if any(v<0 for v in result['predictions'].values()):result['flags'].append('Negative raw barrier prediction; physically invalid, not clipped')
    result['flags'].append('Developmental barrier estimate; not conductivity, synthesis feasibility, or an experimentally validated material ranking')
    return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--request',type=Path,required=True);parser.add_argument('--mode',choices=['xgboost','neural','hybrid','ensemble','all'],default='all');args=parser.parse_args()
    print(json.dumps(predict(json.loads(args.request.read_text()),args.mode),indent=2))

if __name__=='__main__':main()
