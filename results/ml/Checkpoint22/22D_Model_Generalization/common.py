"""Reuse CP21 estimators, frozen graph representations and target-free inputs."""
import sys,os,json,copy
sys.dont_write_bytecode=True
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[key]='1'
from preflight import OUT,ROOT,CP21,sha,dump
sys.path[:0]=[str(CP21/'XGBoost'),str(CP21/'IonPath_ALIGNN'),str(CP21),str(ROOT)]
import numpy as np,pandas as pd
import learning,readouts
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from feature_rules import SYM,add_symmetry

# Existing final-site counterparts were computed by the same CP21 definitions.
# Exactly five algebraic aliases;no additional atomic calculations or descriptors.
OLD_BLOCKS=json.loads((CP21/'XGBoost/feature_blocks_v1.json').read_text())

def sym_names(names):return [SYM[k][0] if k in SYM else k for k in names]
BLOCKS={**OLD_BLOCKS,'Sym_Combined':sym_names(OLD_BLOCKS['Combined_Physics']),'Sym_Core':sym_names(OLD_BLOCKS['CP19_12'])}
BLOCKS['Sym_No_Voronoi']=[k for k in BLOCKS['Sym_Combined'] if not any(s in k.lower() for s in ['voro','face_effective'])]
BLOCKS['Sym_No_Topology']=[k for k in BLOCKS['Sym_Combined'] if 'persistence' not in k]

def data_table():
    data=pd.read_csv(CP21/'Data/LiTraj_Physics_Features_v1.csv').reset_index(drop=True)
    parents=pd.read_csv(CP21/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id')
    metadata=pd.DataFrame({name:data.material_id.map(parents[name]) for name in ['formula','normalized_composition','spacegroup_number','composition_group']})
    data=pd.concat([data,metadata],axis=1).copy()
    data['fit_group']=data.structure_group
    return add_symmetry(data)

def load_arrays():
    path=OUT/'runtime/population_arrays.npz';path.parent.mkdir(exist_ok=True)
    if path.exists():
        with np.load(path) as a:return {k:a[k] for k in a.files}
    data,arrays=readouts.load_population('B')
    assert list(data.source_record_id)==list(data_table().source_record_id)
    arrays={k:v for k,v in arrays.items() if k in ['combined','bank','bank_mask','bank_distance']}
    np.savez(path,**arrays);return arrays

def score(y,p,groups):
    y,p=np.asarray(y,float),np.asarray(p,float);r=learning.metrics(y,p,groups)
    r['mean_bias_eV']=float(np.mean(p-y));r.pop('bias_eV');r.pop('structure_ID_mae_eV')
    for cutoff in [1.,2.]:
        mask=y>=cutoff;r[f'high_ge{int(cutoff)}_n']=int(mask.sum());r[f'high_ge{int(cutoff)}_MAE_eV']=float(np.mean(abs(p[mask]-y[mask]))) if mask.any() else None
    return r

def recipes(task,seed):
    old=json.loads((CP21/'XGBoost/training_protocol.json').read_text());base=old['endpoint_recipes'];result={}
    def put(name,source,block='Sym_Combined',residual=False,bvse=None):
        r=copy.deepcopy(source);r.update(feature_block=block,recipe_id=name)
        if r['family'] in ['RF','XGB']:r['parameters']['random_state']=seed
        if bvse is None:bvse=task=='C'
        r['use_BVSE']=bvse
        if residual:r['target_mode']='residual_BVSE'
        result[name]=r
    for name,oldname in [('Median','Median'),('GP','GP_fixed'),('RF','RF_leaf2')]:put(name,base[oldname])
    for name,oldname in [('XGB_sym_pseudo','XGB_pseudohuber'),('XGB_sym_depth3','XGB_depth3')]:put(name,base[oldname])
    oldname='XGB_pseudohuber' if task=='B' else 'XGB_depth3'
    put('XGB_original_recipe',base[oldname],block='Combined_Physics')
    put('XGB_Core_ablation',base['XGB_shallow'],block='Sym_Core')
    put('XGB_NoVoronoi_ablation',base['XGB_shallow'],block='Sym_No_Voronoi')
    put('XGB_NoTopology_ablation',base['XGB_shallow'],block='Sym_No_Topology')
    if task=='C':
        put('Raw_BVSE',dict(family='Raw_BVSE',parameters={},weighting='unweighted',feature_block='BVSE_scalar'),block='BVSE_scalar')
        put('Linear_BVSE',dict(family='Linear',parameters={},weighting='equal_group',feature_block='BVSE_scalar'),block='BVSE_scalar')
        put('Residual_XGB_depth3',base['XGB_depth3'],residual=True)
        put('Residual_XGB_pseudo',base['XGB_pseudohuber'],residual=True)
        put('Residual_RF',base['RF_leaf2'],residual=True)
    return result

TRANSFORM_CACHE={};GRAPH_TRANSFORM_CACHE={}
def neural_transform(data,arrays,indices,kind,task):
    # Cache is keyed by the exact training IDs;it never crosses a fit partition.
    indices=np.asarray(indices);key=(tuple(indices),kind,task)
    if key in TRANSFORM_CACHE:return TRANSFORM_CACHE[key]
    virtual=kind=='Virtual_Attention';physics=kind=='Gated_Physics'
    graphkey=tuple(indices)
    if graphkey not in GRAPH_TRANSFORM_CACHE:
        GRAPH_TRANSFORM_CACHE[graphkey]=readouts.FeatureTransform(32,False).fit(arrays,data,indices,'combined',False,False)
    # Identical training-partition graph PCA is shared read-only across heads.
    # This removes repeated SVD allocations without changing any transformation.
    tr=copy.copy(GRAPH_TRANSFORM_CACHE[graphkey]);tr.virtual=virtual;tr.physics=physics;tr.bvse=task=='C'
    if virtual:
        nodes=arrays['bank'][indices][arrays['bank_mask'][indices]]
        tr.node_scaler=StandardScaler().fit(nodes)
        tr.node_pca=PCA(min(16,nodes.shape[0]-1,nodes.shape[1]),svd_solver='full').fit(tr.node_scaler.transform(nodes))
        tr.node_pc_scale=StandardScaler().fit(tr.node_pca.transform(tr.node_scaler.transform(nodes)))
    names=BLOCKS['Sym_Core'].copy() if physics else []
    if virtual:names+=['edge_length_A']
    if kind=='Path_MLP':names+=['edge_length_A','MIC_length_A','segment_covalent_clearance_A']
    if task=='C':names+=['BVSE_input_eV']
    tr.phys_names=list(dict.fromkeys(names));x=data.iloc[indices][tr.phys_names].to_numpy(float)
    tr.median=np.array([np.median(a[np.isfinite(a)]) if np.isfinite(a).any() else 0. for a in x.T])
    x=np.where(np.isfinite(x),x,tr.median);tr.phys_scaler=StandardScaler().fit(x) if names else None
    TRANSFORM_CACHE[key]=tr;return tr
