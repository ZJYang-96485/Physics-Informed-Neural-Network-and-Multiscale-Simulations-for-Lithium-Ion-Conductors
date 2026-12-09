"""Fresh size, aspect, and mean-texture counterexample experiments."""
from concurrent.futures import ProcessPoolExecutor
import time
import pandas as pd
from campaign import STAGE, OUT, LEDGER, spec, freeze, safe, tables, jwrite

def main():
    t=time.perf_counter()
    plan=[]
    for i in range(6):
        for ratio in (4.,8.):
            for beta in (.02,.10):
                for frac in (.33,.50,.67):
                    for arch in ("connected","interrupted"):
                        plan.append(spec(239900+i,"high_jitter",2,"texture_counterexample",arch,ratio,beta,
                                         fraction=frac,disp=8.))
    for i in range(5):
        for family in ("coarse","equiaxed","dense","elongated"):
            for beta in (0.,.03,.13):
                for arch in ("connected","interrupted"):
                    plan.append(spec(240100+i,family,2,"size_aspect",arch,8.,beta,
                                     context=["coarse","equiaxed","dense","elongated"].index(family),
                                     disp=0.,fraction=.5))
    freeze(STAGE/"Size_Aspect_Texture_Registration.json",plan)
    LEDGER.mkdir(exist_ok=True,parents=True)
    rows=[]; errors=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for a,e in pool.map(safe,plan,chunksize=2):
            if e:
                errors.append(e)
            else:
                rows.append(a)
    d=tables(rows,OUT/"Size_Aspect_Texture_Cases.csv")
    jwrite(OUT/"Size_Aspect_Texture_Verification.json",dict(planned=len(plan),qualified=int(d.qualified.sum()),
          runs=len(d),parents=int(d.parent.nunique()),elapsed_s=time.perf_counter()-t,errors=errors,
          meshes=sum(len(x["meshes"]) for x in rows)))
    print(d.groupby("partition").qualified.agg(["sum","count"]).to_string(),flush=True)

if __name__=="__main__":
    main()
