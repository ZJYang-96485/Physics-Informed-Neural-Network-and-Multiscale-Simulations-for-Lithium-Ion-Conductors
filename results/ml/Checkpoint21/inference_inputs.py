"""Validated target-blind inference shared by the independent model families."""
from pathlib import Path
import sys,json,tempfile,subprocess
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(OUT/'XGBoost'),str(ROOT/'results/ml/Checkpoint20A/XGBoost')]
from edge_features import as_structure,edge_features
from generate_features import old_schema_analogue
from checkpoint20a_features import endpoint_features
from src.transport.checkpoint18_geometry import certified_image_search

def validate(request,task):
    bad={'target','target_eV','migration_barrier_eV','em_dft','energy','energy_total_eV','forces','forces_eV_per_angstrom','highest_energy_image_index','NEB_images','neb_images','DFT_peak','transition_state'}
    def scan(value):
        if isinstance(value,dict):
            if set(value)&bad:raise ValueError('Target/path-output information prohibited')
            for child in value.values():scan(child)
        elif isinstance(value,list):
            for child in value:scan(child)
    scan(request)
    if task not in ['A','B','C']:raise ValueError('Only pre-target A/B/C interfaces are exposed')
    if request.get('lattice_units')!='angstrom' or request.get('final_endpoint_independently_available') is not True:raise ValueError('Explicit angstrom units and independent final endpoint required')
    mover=request.get('mover_index')
    if isinstance(mover,bool) or not isinstance(mover,int):raise ValueError('Integer mover index required')
    a,b=as_structure(request['initial']),as_structure(request['final'])
    if a.species!=b.species or not 0<=mover<len(a):raise ValueError('Verified same ordered atoms and valid mover required')
    if a[mover].specie.symbol not in ({'Li','Na'} if task=='A' else {'Li'}):raise ValueError('Mobile-ion outside task training population')
    if request.get('mobile_ion')!=a[mover].specie.symbol:raise ValueError('Explicit matching mobile_ion required')
    for s in [a,b]:
        d=s.distance_matrix;np.fill_diagonal(d,np.inf)
        if not np.isfinite(s.cart_coords).all() or d.min()<1e-6:raise ValueError('Invalid/coincident atoms')
    vector=request.get('specified_edge_vector_A')
    if task in ['B','C'] and vector is None:raise ValueError('Explicit source migration-edge vector required for LiTraj task')
    if vector is not None:
        v=np.asarray(vector,float)
        if v.shape!=(3,) or not np.isfinite(v).all() or np.linalg.norm(v)<1e-8:raise ValueError('Nonzero finite specified edge vector required')
        if not np.allclose(a.lattice.matrix,b.lattice.matrix,atol=1e-8,rtol=0):raise ValueError('Specified edge requires verified common cell')
        delta=v-(b.cart_coords[mover]-a.cart_coords[mover]);residual,_=certified_image_search(a.lattice.matrix,delta@np.linalg.inv(a.lattice.matrix))
        if np.linalg.norm(residual)>1e-5:raise ValueError('Specified edge does not close to the final endpoint')
    if task=='C' and (request.get('BVSE_is_independently_computed') is not True or request.get('BVSE_units')!='eV' or not isinstance(request.get('BVSE_input_eV'),(int,float)) or not np.isfinite(request['BVSE_input_eV']) or request['BVSE_input_eV']<0):raise ValueError('C requires independently calculated,corresponding BVSE profile range in eV;no estimated or122k-unmatched replacement')
    if task=='C' and (request.get('BVSE_same_structure_and_edge_verified') is not True or request.get('BVSE_input_contract')!='paired_independent_preconditioner_range'):raise ValueError('Declare verified same structure/edge and paired_independent_preconditioner_range contract for C')
    return a,b,mover,vector

def physical_frame(request,task):
    a,b,m,vector=validate(request,task);new,cert=edge_features(a,b,m,vector);values=old_schema_analogue(a,b,m,new)
    if task=='A':
        old,proof=endpoint_features(a,b,m);values.update(old)
        values.update(cp19_initial_radial_distortion=old['x20_initial_radial_distortion'],cp19_initial_anion_q4=old['x20_initial_Q4'],cp19_initial_point_voronoi_A3=old['x20_initial_voronoi_A3'])
    values.update(new)
    if task=='C':values['BVSE_input_eV']=float(request['BVSE_input_eV'])
    return pd.DataFrame([values]),cert

def endpoint_embedding(request,task):
    validate(request,task);runtime=OUT/'IonPath_ALIGNN/inference_runtime';runtime.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=runtime) as name:
        folder=Path(name);inp=folder/'request.json';out=folder/'embeddings.npz';inp.write_text(json.dumps(dict(structures=[dict(key=k,structure=request[k],mover_index=request['mover_index']) for k in ['initial','final']])))
        command=[str(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python'),str(OUT/'IonPath_ALIGNN/encode_inference.py'),'--input',str(inp),'--output',str(out)];subprocess.run(command,check=True,capture_output=True,text=True);z=np.load(out);gi,gf=z['initial::global'],z['final::global'];li,lf=z['initial::local'],z['final::local'];dg,dl=gf-gi,lf-li
        if task!='A':dg,dl=abs(dg),abs(dl)
        return np.r_[(gi+gf)/2,dg,(li+lf)/2,dl][None,:]
