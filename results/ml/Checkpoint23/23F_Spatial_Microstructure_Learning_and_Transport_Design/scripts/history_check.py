"""Read the frozen 23E result tables and pin the handoff without changing them."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import time
import numpy as np
import pandas as pd

R=Path(__file__).resolve().parents[1]
A=R.parents[3]
E=next(R.parent.glob("23E_Learning*"))
D=E/"data"
files={}

def pin(p):
    with p.open("rb") as f:
        checksum=hashlib.file_digest(f,"sha256").hexdigest()
    files[p.relative_to(A).as_posix()]=checksum
    return p

s=pd.read_csv(pin(D/"Same_Histogram_Contrasts.csv"))
a=s[np.isclose(s.ratio,8)&np.isclose(s.beta,.015)].iloc[0]
assert a.both_qualified and a.resolved and a.treatment=="parallel" and a.comparison=="series"
np.testing.assert_allclose([a.F_treatment,a.F_comparison],[.527177,.218579],atol=2e-6,rtol=0)
t=pd.read_csv(pin(D/"Matched_3D_Contrasts.csv"))
b=t[np.isclose(t.ratio,8)&np.isclose(t.beta,.015)&t.axis.eq(0)].iloc[0]
assert b.resolved
np.testing.assert_allclose([b.aligned_F,b.serial_F],[.527236,.218579],atol=2e-6,rtol=0)
p=pd.read_csv(pin(D/"Design_Verification_Contrasts.csv"))
u=p[p.selection_method.eq("bayes_EI")&p.validation_type.eq("independent")]
assert len(u)==10 and u.qualified.all() and u.resolved_positive.all() and (u.groupby("beta").size()==5).all()
m=pd.read_csv(pin(D/"GP_benchmark_summary.csv"))
v=m[m.partition.eq("23C locked")&m.model.eq("Selected Matérn")].iloc[0]
assert int(v.groups_scored)==24
np.testing.assert_allclose([v.Hill_MAE_log10,v.MAE_log10],[.040988554760857,.0255521813708609],atol=1e-12,rtol=0)
g=pd.read_csv(pin(D/"GP_frozen_evaluation_predictions.csv"))
q=g[g.partition.eq("23C locked")&g.model.eq("Selected Matérn")]
assert q.group.nunique()==24 and (q.F>0).sum()==66 and (q.F==0).sum()==2
for p1 in [E/"bundle/Checkpoint23E_Portable_Reproduction.zip",E/"models/Hill_Matern_GP.json",
           E/"figures/Friday_Presentation/Presentation/Flagship_Figure_01_Microstructure_Transport.pdf",
           E/"figures/Friday_Presentation/Presentation/Flagship_Figure_02_Physics_Informed_Predictions.pdf"]:
    pin(p1)
for orig,target in [(E/"models/Hill_Matern_GP.json",R/"models/Frozen_23E_Hill_Matern_GP.json"),
                    (E/"sources/reproduction/Site5_Native_Masks.npz",R/"sources/Site5_Native_Masks.npz"),
                    (D/"Five_Cathode_Comparison.csv",R/"sources/Inherited_Five_Cathode_Comparison.csv"),
                    (D/"LNMO_Reserve_Comparison.csv",R/"sources/Inherited_LNMO_Reserve_Comparison.csv")]:
    pin(orig)
    shutil.copyfile(orig,target)
rve=pd.read_csv(pin(D/"RVE_Continuation_Basis.csv"))
assert not rve.population_RVE_qualified.any()
out={"audit_unix":time.time(),"archive_head":subprocess.check_output(["git","-C",str(A),"rev-parse","HEAD"],text=True).strip(),
     "parallel_series_2d":[a.F_treatment,a.F_comparison],"parallel_series_3d":[b.aligned_F,b.serial_F],
     "independent_bayes_positive":u.groupby("beta").size().to_dict(),
     "locked_23C_Hill_and_GP_MAE":[v.Hill_MAE_log10,v.MAE_log10],
     "independent_measured_transport_available":False,
     "registered_measured_3D_volume_admitted":False,"sources":files}
(R/"sources/Frozen_23E_Handoff.json").write_text(json.dumps(out,indent=2),encoding="utf8")
print({k:v for k,v in out.items() if k!="sources"},flush=True)
