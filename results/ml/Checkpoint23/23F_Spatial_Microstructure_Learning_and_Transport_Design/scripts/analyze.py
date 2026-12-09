"""Paired mechanism tests and interpretation limited to registered numerical conditions."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from campaign import ROOT,OUT,LEDGER,jwrite

rng=np.random.default_rng(239002)

def interval(x):
    values=np.asarray(x,float)
    a=rng.choice(values,(12000,len(values)),replace=True).mean(1)
    return list(np.quantile(a,[.025,.975]))

def flatten(d,mode,control,keys):
    good=d[d.qualified]
    a=good[good.architecture.eq(mode)].set_index(keys)
    b=good[good.architecture.eq(control)].set_index(keys)
    ix=a.index.intersection(b.index)
    a,b=a.loc[ix].reset_index(),b.loc[ix].reset_index()
    rows=a[keys].assign(treatment=mode,control=control,
               case_treated=a.id,case_control=b.id,F_treated=a.F,F_control=b.F,
               gain=a.F-b.F,mesh_envelope=a.mesh_delta+b.mesh_delta,both_qualified=True,
               geometry_equal=a.geometry_sha256.eq(b.geometry_sha256),
               conventional_Hill_difference=a.H-b.H if "H" in a else np.nan,
               fast_treated=a.graph_fast_spanning if "graph_fast_spanning" in a else False,
               fast_control=b.graph_fast_spanning if "graph_fast_spanning" in b else False,
               texture_hash_equal=a.orientation_multiset_sha256.eq(b.orientation_multiset_sha256))
    rows["resolved"]=abs(rows.gain)>rows.mesh_envelope.clip(lower=1e-10)
    return rows

def summary(d,keys):
    out=[]
    for index,g in d.groupby(keys):
        levels=index if isinstance(index,tuple) else (index,)
        values=g.groupby("parent").gain.mean().to_numpy()
        lo,hi=interval(values)
        out.append(dict(zip(keys,levels))|dict(parent_count=len(values),pair_count=len(g),mean_delta_F=float(values.mean()),
                   CI_low=lo,CI_high=hi,resolved_positive=int((g.resolved & g.gain.gt(0)).sum()),
                   resolved_negative=int((g.resolved & g.gain.lt(0)).sum())))
    return pd.DataFrame(out)

def main():
    a=pd.read_csv(OUT/"Core_Spatial_Features_and_Transport.csv")
    b=pd.read_csv(OUT/"Sensitivity_Spatial_Features_and_Transport.csv")
    c=pd.read_csv(OUT/"Size_Aspect_Texture_Cases.csv")
    readout=a[a.partition.isin(["test","held_family","dimension_transfer"])]
    keys=["partition","parent","context","axis","ratio","beta","family"]
    d=pd.concat([flatten(readout,"connected",name,keys) for name in ("interrupted","bottleneck","random","correlated",
                 "clustered","dispersed")],ignore_index=True)
    assert d.geometry_equal.all() and d.texture_hash_equal.all()
    assert d.conventional_Hill_difference.abs().max()<2e-14
    d.to_csv(OUT/"Independent_Matched_Geometry_Contrasts.csv",index=False)
    stats=summary(d,["partition","control"])
    stats.to_csv(OUT/"Independent_Intervention_Summary.csv",index=False)

    main=b[b.partition.eq("sensitivity")]
    ff=flatten(main,"connected","interrupted",["parent","ratio","beta"])
    table=summary(ff,["ratio","beta"])
    table.to_csv(OUT/"Connectivity_Anisotropy_Boundary_Design_Map.csv",index=False)
    ff.to_csv(OUT/"Connectivity_Anisotropy_Boundary_Pairs.csv",index=False)
    # Descriptive orthogonal variance decomposition on equally weighted, registered
    # factorial levels, averaged by six independent geometry parents.
    m=ff.pivot_table(index="ratio",columns="beta",values="gain").to_numpy()
    grand=m.mean()
    total=float(((m-grand)**2).mean())
    av=float(((m.mean(axis=1)-grand)**2).mean())
    bv=float(((m.mean(axis=0)-grand)**2).mean())
    af=dict(contrast="connected minus interrupted",tier="balanced discrete factorial, parent means",
            variance_fraction_ratio=av/total,variance_fraction_beta=bv/total,
            variance_fraction_interaction=(total-av-bv)/total)
    jwrite(OUT/"Balanced_Factorial_Effects.json",af)

    transition=b[b.partition.eq("transition")].copy()
    transition.to_csv(OUT/"Connectivity_Transition.csv",index=False)
    texture=c[c.partition.eq("texture_counterexample")&c.qualified]
    index=["parent","ratio","beta"]
    moderately=texture[texture.architecture.eq("connected")&texture.fraction.eq(.50)].set_index(index)
    strong=texture[texture.architecture.eq("interrupted")&texture.fraction.eq(.67)].set_index(index)
    join=moderately.join(strong,lsuffix="_moderate",rsuffix="_strong",how="inner")
    result=join[["F_moderate","F_strong","V_moderate","V_strong","H_moderate","H_strong",
                 "mesh_delta_moderate","mesh_delta_strong","graph_fast_spanning_moderate","graph_fast_spanning_strong"]].copy()
    result["orientation_mean_improvement_from_strong"]=result.V_strong-result.V_moderate
    result["moderate_transport_advantage"]=result.F_moderate-result.F_strong
    result["counterexample_resolved"]=result.moderate_transport_advantage.gt(result.mesh_delta_moderate+result.mesh_delta_strong)&result.orientation_mean_improvement_from_strong.gt(0)
    result.to_csv(OUT/"Strong_Texture_Counterexamples.csv")

    classes=b[b.partition.eq("tensor_class")]
    tc=pd.concat([flatten(classes,"connected",k,["parent","beta","tensor_class"]) for k in
                  ("radial","tangential","interrupted")],ignore_index=True)
    summary(tc,["tensor_class","beta","control"]).to_csv(OUT/"Tensor_Class_Design_Contrasts.csv",index=False)
    ring=b[b.partition.eq("annular")]
    rings=pd.concat([flatten(ring,"radial",k,["parent","ratio","beta"]) for k in ("random","tangential")],ignore_index=True)
    summary(rings,["ratio","beta","control"]).to_csv(OUT/"Annular_Drive_Comparison.csv",index=False)
    sizes=c[c.partition.eq("size_aspect")&c.qualified].copy()
    size=sizes.groupby(["family","beta","architecture"]).agg(F=("F","mean"),H=("H","mean"),
         grains=("grain_count","mean"),aspect=("aspect_mean","mean"),GbDensity=("grain_boundary_density","mean"),
         parents=("parent","nunique")).reset_index()
    size.to_csv(OUT/"Grain_Size_and_Aspect_Design_Map.csv",index=False)

    # Representative paired held geometry: target the median effect, then require topology contrast.
    m=d[d.partition.eq("test")&d.control.eq("interrupted")]
    q=m[m.resolved&m.fast_treated&~m.fast_control].copy()
    q["med_distance"]=abs(q.gain-m.gain.median())
    p=q.sort_values(["med_distance","parent","context"]).iloc[0]
    np.testing.assert_allclose(p.conventional_Hill_difference,0.,atol=1e-12)
    prov=dict(select_rule="Resolved held-out connected/ interrupted pair with verified topology difference and absolute effect nearest to the overall held-out median",
              selected_parent=int(p.parent),context=int(p.context),axis=int(p.axis),
              ids=[p.case_treated,p.case_control],ratio=float(p.ratio),beta=float(p.beta),
              results=[p.F_treated,p.F_control],delta_F=p.gain)
    jwrite(OUT/"Flagship3_Source_Cases.json",prov)
    const=dict(total_core=len(a),core_qualified=int(a.qualified.sum()),sensitivity_cases=len(b),
           sensitivity_qualified=int(b.qualified.sum()),additional_cases=len(c),additional_qualified=int(c.qualified.sum()),
           texture_counterexamples=int(result.counterexample_resolved.sum()),texture_cases=len(result),
           high_beta_reduction_at_ratio8=float(table[table.ratio.eq(8)].sort_values("beta").iloc[0].mean_delta_F-
                                               table[table.ratio.eq(8)].sort_values("beta").iloc[-1].mean_delta_F),
           figure_source=prov)
    jwrite(OUT/"Mechanism_Qualification.json",const)
    print(stats[stats.control.eq("interrupted")].to_string(index=False),flush=True)
    print(table.round(4).to_string(index=False),flush=True)
    print(const,flush=True)

if __name__=="__main__":
    main()
