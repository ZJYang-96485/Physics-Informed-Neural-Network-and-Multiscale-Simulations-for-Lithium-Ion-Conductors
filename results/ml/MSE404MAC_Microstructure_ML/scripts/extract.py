"""Archive-only provenance step. Refit the two frozen recipes and export figure data.
The public figure package can be rebuilt without this step. Reads 23H/23I, never writes to them.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parents[1]
D=HERE/'data'
sys.path.insert(0,str(HERE.parents[2]))
from src.cathode_transport.archive import I,H,sha256,fingerprint
from src.cathode_transport.evaluation import rows,FINAL,calibration
from src.cathode_transport.continuum import frame,prepare
from src.cathode_transport.surrogate import Surrogate,Recipe

def export():
    inputs={}
    def note(path):
        inputs[path.relative_to(HERE.parents[2]).as_posix()]=sha256(path)
        return path
    def tab(k):return pd.read_csv(note(I/'data'/(k+'.csv')))
    for p in ['continuum','evaluation','surrogate','registration']:
        note(HERE.parents[2]/f'src/cathode_transport/{p}.py')
    for p in ['learning_h','geometry_g','production_h','numerical_h']:
        note(H/f'scripts/{p}.py')
    note(I/'data/oracle.csv')
    x=rows()
    c=tab('Canonical_Paired_Fidelity').query("partition!='prospective'").set_index('id')
    assert x.id.is_unique and c.index.is_unique and set(c.index)==set(x.id)
    assert c.groupby('parent').geometry_raster_sha256.nunique().max()==1 and c.geometry_raster_sha256.nunique()==104
    assert c.groupby('physical_sha256').parent.nunique().max()==1 and c.groupby('parent').size().eq(18).all()
    assert c.loc[x.id].physical_sha256.tolist()==x.physical_sha256.tolist()
    assert c.loc[x.id].qualified.tolist()==x.qualified.tolist()
    assert x.groupby('parent').partition.nunique().max()==1
    tr=x.partition.eq('anchor')|x.partition.str.startswith('pool_')
    fit=x[tr&x.qualified].copy();cal=x[x.partition.eq('calibration')&x.qualified]
    test=x[x.partition.isin(FINAL)&x.qualified]
    assert [(h.parent.nunique(),len(h)) for h in (fit,cal,test)]==[(60,1080),(12,213),(32,574)]
    assert np.allclose(c.loc[test.id].F2,test.F,atol=1.e-13,rtol=1.e-13)
    assert np.allclose(c.loc[test.id].F1,test.F_low,atol=1.e-13,rtol=1.e-13)
    assert test.physical_sha256.nunique()==526
    prior=tab('Heldout_Predictions')
    z=test[['id','parent','partition','family','kind','ratio','architecture','axis','regime','beta','tau','physical_sha256','F','F_low','mesh_delta']].copy().set_index('id')
    z.columns=[dict(F='reference',F_low='coarse').get(k,k) for k in z]
    choices=json.loads(note(I/'stages/Frozen_Model_Selection.json').read_text())
    diagnostics={}
    for name,col in [('input_only','input_gp'),('coarse_assisted','assisted')]:
        gp=Surrogate(Recipe(**choices[name])).fit(fit)
        q,_=calibration(gp,cal)
        y=gp.predict(test)
        expected=prior[prior.model==name].set_index('id').loc[z.index]
        peakerr=float(np.max(abs(y['pred']-expected.pred.to_numpy())))
        assert peakerr<1e-8
        for k in ['joint_lower','joint_upper']:assert np.allclose(y[k],expected[k],rtol=1e-8,atol=1e-9)
        z[col]=expected.pred
        if col=='assisted':z[['lower','upper']]=expected[['joint_lower','joint_upper']]
        diagnostics[name]=dict(model=choices[name],calibration=q,coefficients=gp.rho.tolist(),max_refit_absolute_deviation=peakerr)
    z['xgboost']=prior[prior.model=='XGBoost'].set_index('id').loc[z.index].pred
    assert np.allclose(z.coarse,prior[prior.model=='Direct coarse FEM'].set_index('id').loc[z.index].pred)
    z.to_csv(D/'test_predictions.csv',float_format='%.16g')
    tab('Matched_Budget_Model_Comparison').query("evaluation=='matched total'").to_csv(D/'learning_curve.csv',index=False)
    gains=tab('Heldout_Paired_Gains')
    gains[gains.baseline.isin(['Direct coarse FEM','input_only'])].to_csv(D/'paired_gains.csv',index=False)
    # First equiaxed layered parent in the high-anisotropy cohort. Preserve all three assignments.
    demo=331100
    geos=[];orig=None
    for s in test[(test.parent==demo)&(test.axis==0)&(test.regime=='bulk')].to_dict('records'):
        g,K,features=prepare(s)
        assert features['physical_sha256']==s['physical_sha256']
        assert c.loc[s['id'],'geometry_raster_sha256']==fingerprint(g.labels.tolist())
        if orig is None:orig=g.labels.copy()
        assert np.array_equal(orig,g.labels) and features['texture_pair_error']<2e-14
        geos.append(dict(architecture=s['architecture'],Dxx=K[:,0,0].tolist()))
    labels=orig.ravel()
    assert np.all(labels>=0)
    vox=pd.DataFrame(np.indices(orig.shape).reshape(3,-1).T,columns=['x','y','z'])
    vox['grain']=labels
    for r in geos:vox[r['architecture']]=np.array(r['Dxx'])[labels]
    vox.to_csv(D/'example_voxels.csv',index=False,float_format='%.16g')
    diagnosis=dict(parent=demo,shapes=104,fit_rows=len(fit),calibration_rows=len(cal),test_rows=len(test),models=diagnostics,source_sha256=inputs)
    (D/'provenance.json').write_text(json.dumps(diagnosis,indent=2)+'\n',encoding='utf8')
    print(diagnostics)
if __name__=='__main__':export()
