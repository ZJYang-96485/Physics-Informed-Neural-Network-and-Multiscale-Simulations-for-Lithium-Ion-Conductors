"""Lock target-independent outer/inner splits and bounded model search before fits."""
from fractions import Fraction
from functools import reduce
from math import gcd
import numpy as np,pandas as pd
from pymatgen.core import Composition
from sklearn.model_selection import GroupKFold
from common import *
environment()
def host(formula):
    c=Composition(formula);v={str(e):Fraction(str(x)).limit_denominator(1000000) for e,x in c.items() if str(e)!='Li'}
    total=sum(v.values());return ';'.join(f'{e}:{v[e]/total}' for e in sorted(v))
def work():
    d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv')
    keys=d.formula.map(host).tolist();parent=list(range(len(d)))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(a,b):parent[root(b)]=root(a)
    for values in [d.structure_group.tolist(),keys]:
        first={}
        for i,v in enumerate(values):
            if v in first:union(first[v],i)
            else:first[v]=i
    roots=[root(i) for i in range(len(d))];labels={v:f'host_component_{i:04d}' for i,v in enumerate(sorted(set(roots)))}
    groups=pd.DataFrame(dict(source_record_id=d.source_record_id,framework_group=d.structure_group,host_composition_key=keys,host_component=[labels[v] for v in roots]))
    groups.to_csv(OUT/'group_registry.csv',index=False)
    outer=[];inner=[]
    for scheme,col in [('framework','framework_group'),('host_chemistry','host_component')]:
        values=groups[col].to_numpy()
        for fold,(tr,te) in enumerate(GroupKFold(3).split(d,groups=values)):
            assert not set(values[tr])&set(values[te])
            for ix in range(len(d)):outer.append(dict(scheme=scheme,outer_fold=fold,source_record_id=d.source_record_id.iloc[ix],role='train' if ix in set(tr) else 'test',validation_group=values[ix]))
            for infold,(a,b) in enumerate(GroupKFold(2).split(tr,groups=values[tr])):
                for rel in b:inner.append(dict(scheme=scheme,outer_fold=fold,inner_fold=infold,source_record_id=d.source_record_id.iloc[tr[rel]],validation_group=values[tr[rel]]))
    # Deployment selection is independent of outer scores: all-data inner grouping only.
    for infold,(a,b) in enumerate(GroupKFold(2).split(d,groups=groups.host_component)):
        for ix in b:inner.append(dict(scheme='deployment',outer_fold=-1,inner_fold=infold,source_record_id=d.source_record_id.iloc[ix],validation_group=groups.host_component.iloc[ix]))
    pd.DataFrame(outer).to_csv(OUT/'locked_outer_splits.csv',index=False)
    pd.DataFrame(inner).to_csv(OUT/'locked_inner_splits.csv',index=False)
    protocol=dict(version='CP22M_v1',locked_UTC=now(),seeds=SEEDS,outer_folds=3,inner_folds=2,
        tasks=['P_structural','P_BVSE_aux','P_delta'],primary_scheme='framework',secondary_scheme='host_chemistry',
        target='nonspin-PBE sampled-profile max-minus-min range, eV; not directional barrier or conductivity',
        dataset_sha256=sha(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv'),
        external_lock_sha256=sha(OUT/'locked_external_evidence.csv'),
        outer_sha256=sha(OUT/'locked_outer_splits.csv'),inner_sha256=sha(OUT/'locked_inner_splits.csv'),
        selection_metric='equal-validation-group MAE; mean across inner folds; deterministic first-minimum tie break',
        preprocessing='training-partition-only scaler and randomized 16-PC frozen-encoder transform; no imputation',
        simple={'Ridge':[1.,10.]},
        XGBoost=[dict(max_depth=2,n_estimators=160,learning_rate=.04,min_child_weight=5,reg_lambda=20.,subsample=.85,colsample_bytree=.85),
                 dict(max_depth=3,n_estimators=240,learning_rate=.035,min_child_weight=5,reg_lambda=10.,subsample=.85,colsample_bytree=.85)],
        GP=[dict(kernel='Matern32',max_optimizer_iterations=25),dict(kernel='RBF',max_optimizer_iterations=25)],
        GP_kernel='constant * isotropic stationary kernel + learned WhiteKernel; alpha=1e-6; normalize_y=True; no optimizer restarts',
        AIGINN=[dict(width=32,dropout=.10,weight_decay=.001),dict(width=32,dropout=.25,weight_decay=.01)],
        AIGINN_details=dict(backbone='published frozen bulk ALIGNN; no backbone fine-tuning',head='16 graph PCs + 27 symmetric physics scalars; auxiliary BVSE when required',
            max_epochs=120,patience=15,learning_rate=.002,batch_size=128,early_stop='15% internal training groups only; then refit complete fit partition for selected epoch count',
            direct_nonnegative='Softplus head for direct energy range; unconstrained residual head for delta task',seed_selection='First seed in inner configuration search; all three seeds in outer and deployment refits'),
        ablations=['XGBoost_geometry_only','AIGINN_graph_only'],
        multi_fidelity='Auxiliary observed BVSE and paired delta task; separate cross-fitted low-fidelity XGBoost plus high-fidelity residual model using only structure at query',
        bootstrap=dict(unit='outer validation group',replicates=1000,seed=22190),
        calibration='Report nominal GP Gaussian interval coverage/sharpness and uncertainty/error association; no external calibration claim',
        learning_curves='Fixed-recipe train-only group subsets 25/50/100%; outer test never used to choose size/parameters',
        family_validation='NO-GO unless phase-family annotations and multiple independent systems exist; no formula-only topology labels',
        cross_ion='NO-GO for primary benchmark: zero Na; historical mixed-ion labels remain incompatible',
        publication_holdout='NO-GO: only one compatible computational source publication',
        hardware='existing Mac CPU, one thread; no installs, physical calculations, commits or pushes')
    dump('training_protocol_v1.json',protocol)
    dump('validation_feasibility.json',dict(framework_groups=d.structure_group.nunique(),host_components=len(set(roots)),outer_folds=3,inner_folds=2,
        framework_supported=True,unseen_host_chemistry_supported=True,unseen_nominal_material_claim='Conservative host-composition holdout; do not equate every composition with a verified material phase',
        structural_family='NO-GO: incomplete independently verified topology labels',publication_holdout='NO-GO: one source',Li_to_Na='NO-GO: no qualified Na targets',
        strict_directional_DFT='NO-GO: zero qualified records',external_DFT='NO-GO: zero exact independent path matches'))
INPUTS=[OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv',OUT/'locked_external_evidence.csv',OUT/'feature_blocks.json',Path(__file__),OUT/'common.py']
OUTPUTS=['group_registry.csv','locked_outer_splits.csv','locked_inner_splits.csv','training_protocol_v1.json','validation_feasibility.json']
if __name__=='__main__':stage('02_locked_validation_and_protocol',INPUTS,OUTPUTS,work)
