"""Matched-budget expected improvement and independently resolved robust texture trials."""
from pathlib import Path
import hashlib
import time
import numpy as np
import pandas as pd
from scipy.linalg import cho_factor,cho_solve
from scipy.special import ndtr
from scipy.spatial.distance import cdist
from campaign import OUT,STAGE,spec,run_case,freeze,tables,jwrite
from spatial_gp import kernel

DISCOVERY=[
    (238100,"equiaxed",8.,.025,10.),
    (238101,"elongated",4.,.090,22.),
    (238102,"high_jitter",12.,.140,14.),
    (238103,"equiaxed",3.,.010,22.),
]
VERIFY=[
    (239100,"high_jitter",7.,.035,15.),
    (239101,"elongated",5.,.110,18.),
    (239102,"equiaxed",13.,.170,22.),
    (239103,"high_jitter",3.3,.015,26.),
]

def objective(x):
    return float(np.mean(np.sort(x)[:2]))

def cases(recipe,scenarios,stage,bin_id):
    return [spec(parent,family,2,stage,recipe["arch"],ratio,beta,
                 context=i,disp=disp,blend=recipe["blend"],band=recipe["band"],
                 fraction=recipe["fraction"]) for i,(parent,family,ratio,beta,disp) in enumerate(scenarios)]

def candidate_pool():
    return [dict(index=i,arch="blend",blend=b,fraction=f,band=w)
            for i,(b,f,w) in enumerate((b,f,w) for b in (0.,.22,.44,.68,1.)
                            for f in (.33,.50,.67) for w in (.16,.28))]

def evaluate(recipe,scenarios,stage,bin_id,factors):
    rows=[run_case(s,factors=factors) for s in cases(recipe,scenarios,stage,bin_id)]
    values=[r["F"] for r in rows]
    return dict(robust=objective(values),nominal=values[0],values=values,
                min_F=min(values),qualified=all(r["qualified"] for r in rows),
                fe_s=sum(r["wall_s"]-r["preprocess_s"] for r in rows),
                preprocess_s=sum(r["preprocess_s"] for r in rows),
                cpu_s=sum(r["cpu_s"] for r in rows)),rows

def select_next(method,obs,value,pool,z,rng):
    rem=np.array(sorted(set(range(len(pool)))-set(obs)))
    if method=="Random":
        return int(rng.choice(rem))
    if method=="Space filling":
        return int(rem[np.argmax(cdist(z[rem],z[obs]).min(1))])
    known=z[obs]
    length=1.25
    amp=.12
    cov=amp**2*kernel(known,known,length)+.014**2*np.eye(len(known))
    ch=cho_factor(cov,check_finite=False)
    cross=amp**2*kernel(z[rem],known,length)
    center=np.mean(value)
    mu=center+cross@cho_solve(ch,np.asarray(value)-center,check_finite=False)
    sigma=np.sqrt(np.maximum(amp**2-np.sum(cross*cho_solve(ch,cross.T,check_finite=False).T,axis=1),1e-12))
    delta=mu-max(value)
    cut=delta/sigma
    improvement=delta*ndtr(cut)+sigma*np.exp(-.5*cut**2)/np.sqrt(2*np.pi)
    return int(rem[np.argmax(improvement)])

def main():
    start=time.perf_counter()
    recipes=candidate_pool()
    freeze(STAGE/"Robust_Discovery_Registration.json",dict(candidates=recipes,scenarios=[list(x) for x in DISCOVERY],
           methods=["Bayesian EI","Random","Space filling"],starts=3,adaptive_choices=4,replays=8,
           proxy_mesh_subdivisions=[1,2],shared_objective="mean of worst two of four normalized FE scores"))
    X=np.asarray([[x["blend"],x["fraction"],x["band"]] for x in recipes])
    z=(X-X.mean(0))/X.std(0)
    methods=("Bayesian EI","Random","Space filling")
    trials=[]
    over={}; evidence={}
    for i in range(8):
        common=np.random.default_rng(23900+i).choice(len(recipes),3,replace=False).tolist()
        for label in methods:
            known=[]; value=[]
            wall=prep=ml=cpu=0.
            r=np.random.default_rng(24000+i)
            for j in range(7):
                t=time.perf_counter()
                k=int(common[j]) if j<3 else select_next(label,known,value,recipes,z,r)
                incur=time.perf_counter()-t
                ml+=incur
                if k not in over:
                    over[k],evidence[k]=evaluate(recipes[k],DISCOVERY,"robust_discovery",k,(1,2))
                a=over[k]
                wall+=a["fe_s"]; prep+=a["preprocess_s"]; cpu+=a["cpu_s"]
                known.append(k)
                value.append(a["robust"])
                trials.append(dict(replay=i,method=label,selection=j+1,candidate=k,robust=a["robust"],nominal=a["nominal"],
                    best_robust=max(value),best_id=known[int(np.argmax(value))],phase="common" if j<3 else "adaptive",
                    scenario_solves=(j+1)*4,solver_wall_s=wall,geometry_and_descriptor_wall_s=prep,
                    acquisition_ml_wall_s=ml,accounted_total_wall_s=wall+prep+ml,case_CPU_s=cpu))
    trace=pd.DataFrame(trials)
    trace.to_csv(OUT/"Robust_Acquisition_Trace.csv",index=False)
    pd.DataFrame([dict(candidate=k,**over[k]) for k in sorted(over)]).to_csv(OUT/"Robust_Discovery_Oracle.csv",index=False)
    tables([r for rows in evidence.values() for r in rows],OUT/"Robust_Discovery_Cases.csv")

    choice=trace[trace.replay.eq(0)]
    ei=choice[choice.method.eq("Bayesian EI")]
    winner=int(ei.iloc[-1].best_id)
    nominal=int(ei.loc[ei.nominal.idxmax(),"candidate"])
    tests={
        "Bayesian robust":recipes[winner],
        "Nominal-best from EI queries":recipes[nominal],
        "Random search winner":recipes[int(choice[choice.method.eq("Random")].iloc[-1].best_id)],
        "Space-filling search winner":recipes[int(choice[choice.method.eq("Space filling")].iloc[-1].best_id)],
        "Conventional radial":dict(recipes[winner],arch="radial"),
        "Matched mixed texture":dict(recipes[winner],arch="random"),
        "Connectivity heuristic":dict(recipes[winner],arch="connected"),
    }
    freeze(STAGE/"Robust_Independent_Registration.json",
           dict(chosen=tests,scenarios=[list(x) for x in VERIFY],refinement=[2,3,4],frozen_discovery_replay=0))
    validated=[]
    summary=[]
    actual={}
    for name,recipe in tests.items():
        s,rr=evaluate(recipe,VERIFY,"fresh_robust",name,(2,3,4))
        assert s["qualified"]
        validated.extend([dict(r,selection_method=name) for r in rr])
        summary.append(dict(selection=name,index=recipe["index"],architecture=recipe["arch"],blend=recipe["blend"],
                            fraction=recipe["fraction"],band=recipe["band"],**s))
        actual[name]=rr
    tables(validated,OUT/"Robust_Independent_Cases.csv")
    pd.DataFrame(summary).to_csv(OUT/"Robust_Selected_Architectures.csv",index=False)
    rows=[]
    for label,alternative in actual.items():
        if label=="Bayesian robust":
            continue
        for a,b in zip(actual["Bayesian robust"],alternative,strict=True):
            assert a["parent"]==b["parent"]
            observed=a["F"]-b["F"]
            resolution=a["mesh_delta"]+b["mesh_delta"]
            rows.append(dict(alternative=label,parent=a["parent"],ratio=a["ratio"],beta=a["beta"],
                         F_bayes=a["F"],F_alternative=b["F"],difference=observed,mesh_resolution=resolution,
                         resolved_positive=bool(observed>resolution),resolved_negative=bool(observed<-resolution)))
    pd.DataFrame(rows).to_csv(OUT/"Robust_Independent_Comparisons.csv",index=False)
    final=trace[trace.selection.eq(7)].pivot(index="replay",columns="method",values="best_robust")
    rng=np.random.default_rng(236633)
    comp=[]
    for method in ("Random","Space filling"):
        diff=(final["Bayesian EI"]-final[method]).to_numpy()
        ci=np.quantile(rng.choice(diff,(12000,len(diff)),replace=True).mean(1),[.025,.975])
        comp.append(dict(comparator=method,paired_replay_mean=float(diff.mean()),bootstrap_CI=ci.tolist()))
    recon={r["id"]:r for r in validated}
    s=dict(candidates_queried=len(evidence),equal_budget_directional_queries=28,replays=8,
           independent_test_parents=len(VERIFY),winning_bayesian_candidate=winner,nominal_candidate=nominal,
           comparisons=comp,elapsed_s=time.perf_counter()-start,
           discovery_mesh_solves=sum(len(x["meshes"]) for rows in evidence.values() for x in rows),
           validation_mesh_solves=sum(len(x["meshes"]) for x in recon.values()))
    jwrite(OUT/"Robust_Design_Qualification.json",s)
    print(s,flush=True)
    print(pd.DataFrame(summary)[["selection","robust","min_F","nominal"]].to_string(index=False),flush=True)

if __name__=="__main__":
    main()
