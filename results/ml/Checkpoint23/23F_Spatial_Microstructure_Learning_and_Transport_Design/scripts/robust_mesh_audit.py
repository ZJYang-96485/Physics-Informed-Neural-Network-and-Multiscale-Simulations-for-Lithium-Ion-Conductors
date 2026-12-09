"""Repeat the registered equal-query architecture search using qualified mesh pairs."""
import time
import numpy as np
import pandas as pd
from campaign import OUT, STAGE, freeze, jwrite, tables
from robust_design import candidate_pool, DISCOVERY, VERIFY, evaluate, select_next

def main():
    start=time.perf_counter()
    methods=("Bayesian EI","Random","Space filling")
    pool=candidate_pool()
    freeze(STAGE/"Robust_Qualified_Mesh_Replay.json",dict(
        basis="Repeat original policies and seeds at qualifying mesh subdivisions after coarse search",
        parameters=pool,scenarios=[list(x) for x in DISCOVERY],
        independent_verification=[list(x) for x in VERIFY],meshes=[2,3,4],calls_per_replay=7,replays=8))
    x=np.array([[r["blend"],r["fraction"],r["band"]] for r in pool])
    z=(x-x.mean(0))/x.std(0)
    outputs={}
    evidence={}
    trace=[]
    for i in range(8):
        common=np.random.default_rng(23900+i).choice(len(pool),3,replace=False).tolist()
        for method in methods:
            known=[];scores=[]
            generator=np.random.default_rng(24000+i)
            prep=solver=fit=0.
            for j in range(7):
                token=time.perf_counter()
                k=int(common[j]) if j<3 else select_next(method,known,scores,pool,z,generator)
                fit+=time.perf_counter()-token
                if k not in outputs:
                    outputs[k],evidence[k]=evaluate(pool[k],DISCOVERY,"robust_mesh_audit",k,(2,3,4))
                    assert outputs[k]["qualified"],k
                result=outputs[k]
                prep+=result["preprocess_s"]
                solver+=result["fe_s"]
                known.append(k)
                scores.append(result["robust"])
                trace.append(dict(replay=i,method=method,selection=j+1,candidate=k,
                                  scenario_solves=(j+1)*len(DISCOVERY),score=result["robust"],
                                  best_robust=max(scores),best_id=known[int(np.argmax(scores))],
                                  preprocess_s=prep,solver_s=solver,acquisition_s=fit))
    t=pd.DataFrame(trace)
    t.to_csv(OUT/"Robust_Qualified_Mesh_Replay.csv",index=False)
    raws=[r for group in evidence.values() for r in group]
    tables(raws,OUT/"Robust_Qualified_Mesh_Discovery_Cases.csv")
    pivot=t[t.selection.eq(7)].pivot(index="replay",columns="method",values="best_robust")
    rng=np.random.default_rng(236633)
    comparison={}
    for method in methods[1:]:
        d=(pivot[methods[0]]-pivot[method]).to_numpy()
        ci=np.quantile(rng.choice(d,(12000,len(d)),replace=True).mean(1),[.025,.975])
        comparison[method]=dict(mean=float(d.mean()),interval=ci.tolist())
    e=t[t.replay.eq(0)&t.method.eq(methods[0])]
    winner=int(e.iloc[-1].best_id)
    score,validation=evaluate(pool[winner],VERIFY,"fresh_robust",winner,(2,3,4))
    assert score["qualified"]
    tables(validation,OUT/"Robust_Qualified_Mesh_Winner_Verification.csv")
    result=dict(winner=winner,scenarios=len(DISCOVERY),policies=list(methods),comparison=comparison,
                queried_candidates=len(evidence),qualified_cases=len(raws),
                mesh_solves=sum(len(x["meshes"]) for x in raws),
                verification_objective=score["robust"], elapsed_s=time.perf_counter()-start)
    jwrite(OUT/"Robust_Qualified_Mesh_Audit.json",result)
    print(result,flush=True)

if __name__=="__main__":
    main()
