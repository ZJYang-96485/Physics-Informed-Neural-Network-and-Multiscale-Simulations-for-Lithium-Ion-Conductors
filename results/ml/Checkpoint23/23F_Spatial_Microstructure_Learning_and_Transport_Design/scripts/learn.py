"""Group-wise ablations, independent ranking, confidence intervals and 2D-to-3D audit."""
import json
import math
import time
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from xgboost import XGBRegressor
from campaign import ROOT, OUT, jwrite
from descriptors import LEVEL1, LEVEL2, LEVEL3
from spatial_gp import SpatialGP, base_value
from vendor.historical_hill_gp import HillGP

GP={
    "GP conventional": (LEVEL1,"H"),
    "GP spatial": (LEVEL1+LEVEL2,"H"),
    "GP graph": (LEVEL1+LEVEL3,"H"),
    "GP spatial+graph": (LEVEL1+LEVEL2+LEVEL3,"H"),
    "GP graph prior": (LEVEL1+LEVEL2+LEVEL3,"F_graph"),
}
LENGTHS=(.75,1.5,3.)
STATS=LEVEL1+LEVEL2+LEVEL3
TARGETS=("test","held_family","dimension_transfer")
BASES={"Voigt":"V","Reuss":"R","Hill":"H","Grain graph":"F_graph"}

def parent_metric(df,p):
    e=np.log10(np.maximum(p,1e-10)/df.F)
    z=pd.DataFrame({"parent":df.parent,"err":abs(e),"square":e**2,"bias":e})
    return z.groupby("parent")[["err","square","bias"]].mean()

def xgb_data(d,train):
    f=train[list(STATS)].to_numpy()
    X=d[list(STATS)].to_numpy()
    y=np.log10(train.F/base_value(train,"H"))
    return f,X,y

def xgb(train,predict,size):
    f,x,y=xgb_data(predict,train)
    m=XGBRegressor(n_estimators=size,max_depth=3,learning_rate=.055,subsample=.85,
                   colsample_bytree=.8,reg_lambda=1.5,random_state=234321,n_jobs=1)
    m.fit(f,y,verbose=False)
    v=np.minimum(predict.F_upper,base_value(predict,"H")*10**m.predict(x))
    return np.asarray(v), m

def historical(df):
    model=HillGP.load(ROOT/"models/Frozen_23E_Hill_Matern_GP.json")
    bridge=df.assign(F_baseline_Hill=df.H,F_reuss=df.R,log_aniso=df.log_ratio,
          gb_faces_L=df.grain_boundary_density,gb_normal_beta=df.beta,grain_aspect=df.aspect_mean,
          project_variance=df.projection_sd**2,offdiag_norm=df.offdiag,
          adjacent_alignment=df.neighbor_axial_alignment,orientation_S2=df.s2_1,
          grain_S2=df.fast_cluster_2,crack_normal_area=0.,bottleneck_plane=df.solid,
          spanning=df.graph_spanning,in_scope=df.dimension.eq(3)&df.family.eq("equiaxed"))
    # The 23E spatial summaries have different conventions. Compare the unmodified
    # model with declared fallback and a separately identified projection sensitivity.
    normal=model.predict(bridge)
    forced=model.predict(bridge.assign(in_scope=True))
    return normal,forced

def pair_scores(df):
    y=df[df.architecture.isin(["connected","interrupted","bottleneck","random","correlated","clustered","dispersed"])].copy()
    rows=[]
    for ids,g in y.groupby(["partition","model","parent","context","axis"]):
        z=g.set_index("architecture")
        if "connected" not in z.index:
            continue
        a=z.loc["connected"]
        for name in ("interrupted","random","correlated","bottleneck","clustered","dispersed"):
            if name not in z.index:
                continue
            b=z.loc[name]
            true=a.F-b.F
            err=a.mesh_delta+b.mesh_delta
            p=a.pred-b.pred
            rows.append(dict(zip(("partition","model","parent","context","axis"),ids))|
                   dict(control=name,observed_delta=true,predicted_delta=p,resolved=bool(abs(true)>max(err,1e-10)),
                        correct=bool(p*true>1e-12),true_positive=bool(true>0)))
    return pd.DataFrame(rows)

def main():
    t=time.perf_counter()
    d=pd.read_csv(OUT/"Core_Spatial_Features_and_Transport.csv")
    d=d[d.qualified&d.F.gt(0)].copy()
    train=d[d.partition.eq("train")].reset_index(drop=True)
    cal=d[d.partition.eq("calibration")].reset_index(drop=True)
    test=d[d.partition.isin(TARGETS)].reset_index(drop=True)
    assert set(train.parent).isdisjoint(cal.parent) and set(train.parent).isdisjoint(test.parent)
    assert set(cal.parent).isdisjoint(test.parent)
    assert train.parent.nunique()>=25 and cal.parent.nunique()>=9
    choices=[]
    decisions={}
    for model,(features,base) in GP.items():
        for scale in LENGTHS:
            score=[]; duration=0.
            for fit,judge in GroupKFold(5).split(train,groups=train.parent):
                start=time.perf_counter()
                model_fit=SpatialGP.fit(train.iloc[fit],features,base,scale)
                p=model_fit.predict(train.iloc[judge])["pred"]
                duration+=time.perf_counter()-start
                score.extend(parent_metric(train.iloc[judge],p).err)
            choices.append(dict(model=model,scale=scale,group_cv_MAE=float(np.mean(score)),fit_and_score_s=duration))
        decisions[model]=min((x for x in choices if x["model"]==model),key=lambda e:e["group_cv_MAE"])["scale"]
    for n in (120,240):
        metric=[]; ts=time.perf_counter()
        for fit,judge in GroupKFold(5).split(train,groups=train.parent):
            p,_=xgb(train.iloc[fit],train.iloc[judge],n)
            metric.extend(parent_metric(train.iloc[judge],p).err)
        choices.append(dict(model="XGBoost",scale=n,group_cv_MAE=float(np.mean(metric)),fit_and_score_s=time.perf_counter()-ts))
    size=min([x for x in choices if x["model"]=="XGBoost"],key=lambda x:x["group_cv_MAE"])["scale"]
    decisions["XGBoost"]=size
    pd.DataFrame(choices).to_csv(OUT/"Grouped_Model_Selection.csv",index=False)
    jwrite(ROOT/"stages/Model_Configuration_Freeze.json",dict(
        fit_parents=sorted(map(int,train.parent.unique())),calibration_parents=sorted(map(int,cal.parent.unique())),
        selected=decisions,evaluation="model search fixed before new held-set scoring"))

    predictions=[]; costs=[]; transfers=[]; scoring=train.iloc[:1]
    def add(name,data,result):
        v=data[["id","parent","partition","family","context","axis","architecture","F","mesh_delta","F_upper"]].copy()
        v["model"]=name
        for k,u in result.items():
            v[k]=np.asarray(u)
        predictions.append(v)
    for name,base in BASES.items():
        add(name,test,dict(pred=np.minimum(test.F_upper,test[base])))
    p,q=historical(test)
    add("Frozen 23E GP (scope gate)",test,p)
    add("Frozen 23E GP (proxy audit)",test,q)
    start=time.perf_counter()
    p,boost=xgb(train,test,size)
    costs.append(dict(model="XGBoost",fit_and_score_s=time.perf_counter()-start))
    boost.save_model(ROOT/"models/XGBoost_spatial.json")
    add("XGBoost",test,dict(pred=p))
    models={}
    for name,(features,base) in GP.items():
        start=time.perf_counter()
        gp=SpatialGP.fit(train,features,base,decisions[name])
        elapsed=time.perf_counter()-start
        p=gp.predict(cal)
        s=(np.abs(np.log10(cal.F.to_numpy()/p["pred"]))/p["sigma"])
        maxima=pd.Series(s).groupby(cal.parent.to_numpy()).max()
        q_idx=math.ceil((len(maxima)+1)*.9)
        assert q_idx<=len(maxima)
        gp.cal=float(np.sort(maxima)[q_idx-1])
        path=ROOT/"models"/(name.replace(" ","_").replace("+","_")+".npz")
        gp.save(path)
        frozen=SpatialGP.load(path)
        a=time.perf_counter()
        t_pred=frozen.predict(test)
        inf=time.perf_counter()-a
        np.testing.assert_allclose(t_pred["pred"],gp.predict(test)["pred"],rtol=1e-11)
        add(name,test,t_pred)
        costs.append(dict(model=name,fit_s=elapsed,score_s=inf,calibration_parents=len(maxima),
                          conformal_quantile=gp.cal))
        models[name]=gp
        for family in train.family.unique():
            held=train[train.family.eq(family)]
            development=train[~train.parent.isin(held.parent)]
            m=SpatialGP.fit(development,features,base,decisions[name])
            v=parent_metric(held,m.predict(held)["pred"])
            h=parent_metric(held,held.H)
            transfers.append(dict(model=name,held_family=family,parents=len(v),
               grouped_MAE=v.err.mean(),Hill=h.err.mean(),improvement=(h.err-v.err).mean()))
    pd.DataFrame(costs).to_csv(OUT/"Model_Cost_and_Calibration.csv",index=False)
    pd.DataFrame(transfers).to_csv(OUT/"Leave_Family_Out.csv",index=False)

    table=pd.concat(predictions,ignore_index=True)
    table["error"]=np.abs(np.log10(table.pred/table.F))
    coverage=[]
    table.to_csv(OUT/"Independent_Predictions.csv",index=False)
    rng=np.random.default_rng(232411)
    for (part,name),g in table.groupby(["partition","model"]):
        score=parent_metric(g,g.pred)
        base=table[(table.partition==part)&table.model.eq("Hill")]
        hill=parent_metric(base,base.pred)
        delta=(hill.err-score.err).dropna().to_numpy()
        bootstrap=rng.choice(delta,(12000,len(delta)),replace=True).mean(1)
        boot=np.quantile(bootstrap,[.025,.975])
        widths=g.upper-g.lower if "upper" in g else pd.Series(np.nan,index=g.index)
        intervals=g.lower.notna() if "lower" in g else pd.Series(False,index=g.index)
        covered=(g.F.between(g.lower,g.upper) if intervals.any() else pd.Series(False,index=g.index))
        coverage.append(dict(partition=part,model=name,parents=len(score),directions=len(g),
                             MAE_log10=score.err.mean(),RMSE_log10=np.sqrt(score.square.mean()),
                             signed_error_log10=score.bias.mean(),gain_over_Hill=delta.mean(),
                             gain_CI_low=boot[0],gain_CI_high=boot[1],
                             direction_coverage=covered.mean() if intervals.all() else np.nan,
                             parent_joint_coverage=covered.groupby(g.parent).all().mean() if intervals.all() else np.nan,
                             median_interval_width=widths.median() if intervals.all() else np.nan))
    exposure=pd.DataFrame(coverage)
    exposure.to_csv(OUT/"Independent_Metrics.csv",index=False)
    pairs=pair_scores(table)
    pairs.to_csv(OUT/"Independent_Ranking_Details.csv",index=False)
    qualified=pairs[pairs.resolved]
    by=qualified.groupby(["partition","model","control","parent"]).correct.mean()
    ranking=by.groupby(level=[0,1,2]).agg(["mean","count"]).reset_index()
    ranking.rename(columns={"mean":"parent_macro_accuracy","count":"parents"}).to_csv(OUT/"Independent_Ranking_Summary.csv",index=False)

    curve=[]
    new_test=test[test.partition.eq("test")]
    for name in ("GP conventional","GP spatial+graph","GP graph prior"):
        cols,prior=GP[name]
        for draw in range(5):
            order=rng.permutation(train.parent.unique())
            for limit in (5,10,20,30):
                sample=train[train.parent.isin(order[:limit])]
                s=time.perf_counter()
                g=SpatialGP.fit(sample,cols,prior,decisions[name])
                m=parent_metric(new_test,g.predict(new_test)["pred"])
                curve.append(dict(model=name,draw=draw,fit_parents=sample.parent.nunique(),
                                  MAE_log10=m.err.mean(),fit_and_predict_s=time.perf_counter()-s))
    pd.DataFrame(curve).to_csv(OUT/"Learning_Curves.csv",index=False)
    summary=dict(elapsed_s=time.perf_counter()-t,train_parents=train.parent.nunique(),train_rows=len(train),
              calibration_parents=cal.parent.nunique(),calibration_rows=len(cal),test_parents=test.groupby("partition").parent.nunique().to_dict(),
              test_rows=test.groupby("partition").size().to_dict(),group_cv=decisions)
    jwrite(OUT/"Learning_Qualification.json",summary)
    print(exposure[["partition","model","parents","MAE_log10","parent_joint_coverage"]].round(4).to_string(index=False),flush=True)

if __name__=="__main__":
    main()
