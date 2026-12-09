"""Paired parent-bootstrap ablations, exact matching checks, and archive-ready example input."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

root=Path(__file__).resolve().parents[1]
data=root/"data"
read=lambda file: pd.read_csv(data/file)
p=read("Independent_Predictions.csv")
rng=np.random.default_rng(230601)
records=[]
for split,part in p.groupby("partition"):
    v=part.assign(abs_error=part.error.abs()).pivot(index=["parent","id"],columns="model",values="abs_error")
    for base,new in [("GP conventional","GP spatial"),("GP conventional","GP graph"),
                     ("GP conventional","GP spatial+graph"),("GP spatial","GP spatial+graph"),
                     ("GP conventional","GP graph prior"),("Hill","XGBoost")]:
        d=(v[base]-v[new]).groupby("parent").mean().to_numpy()
        sampled=rng.choice(d,size=(20000,len(d)),replace=True).mean(axis=1)
        lo,hi=np.quantile(sampled,[.025,.975])
        records.append(dict(partition=split,baseline=base,candidate=new,parents=len(d),
                            gain_log10=d.mean(),ci_low=lo,ci_high=hi,num_bootstraps=len(sampled)))
pd.DataFrame(records).to_csv(data/"Direct_Paired_Model_Comparisons.csv",index=False)
q=read("Core_Spatial_Features_and_Transport.csv")
counts=q.groupby(["partition","parent","context","axis"]).agg(
    grain_hashes=("geometry_sha256","nunique"),orientation_hashes=("orientation_multiset_sha256","nunique"),
    hill_spread=("H",lambda a:a.max()-a.min()),geometry_controls=("id","size"))
assert (counts[["grain_hashes","orientation_hashes"]]==1).all().all()
assert counts.hill_spread.max()<1e-13
m=read("Independent_Matched_Geometry_Contrasts.csv")
a=q.groupby(["partition","parent","context","axis","architecture"])[["lineal_path_2","graph_fast_spanning","graph_min_cut"]].first()
c=m[m.control.eq("interrupted")].set_index(["partition","parent","context","axis"])
summary=[]
for part,df in c.groupby(level=0):
    sel=a.loc[part].astype(float)
    z=df.droplevel(0)
    delta=sel.xs("connected",level="architecture")-sel.xs("interrupted",level="architecture")
    together=z[["gain"]].join(delta).groupby("parent").mean()
    for col in delta:
        rho=None if together[col].nunique()<2 else float(spearmanr(together[col],together.gain).statistic)
        summary.append(dict(partition=part,descriptor=col,parent_count=len(together),
                            association_spearman=rho,mean_descriptor_change=float(together[col].mean())))
pd.DataFrame(summary).to_csv(data/"Descriptor_Intervention_Associations.csv",index=False)
l=read("Learning_Curves.csv")
lc=l.groupby(["model","fit_parents"]).MAE_log10.agg(
    draws="size",median="median",min_draw="min",max_draw="max",
    p10=lambda x:x.quantile(.1),p90=lambda x:x.quantile(.9)).reset_index()
lc.to_csv(data/"Learning_Curve_Parent_Summary.csv",index=False)
src=json.loads((data/"Flagship3_Source_Cases.json").read_text())
with np.load(root/"runs"/"fe"/(src["ids"][0]+"_fields.npz")) as z:
    np.savez_compressed(data/"Descriptor_Example_Input.npz",grain=z["grain"],u=z["u"])
out=dict(matched_sets=len(counts),maximum_hill_spread=float(counts.hill_spread.max()),
         maximum_absolute_texture_moment_difference=float(q.texture_moment_max_change.abs().max()),
         core_max_relative_mesh_change=float(q.relative_mesh_change.max()),
         descriptor_example_case=src["ids"][0],mean_core_target=float(q.F.mean()))
(data/"Statistical_Audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
