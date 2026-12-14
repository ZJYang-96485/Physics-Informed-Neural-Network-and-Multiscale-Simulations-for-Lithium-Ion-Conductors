"""Verify the Checkpoint 23V review with Python's standard library."""
from pathlib import Path
import csv, hashlib, json, re, math, statistics
root = Path(__file__).resolve().parent
def read(rel):
    return (root/rel).read_text(encoding="utf-8")
def rows(rel):
    with (root/rel).open(encoding="utf-8",newline="") as handle:
        return list(csv.DictReader(handle))
def data(name):
    return rows("data/"+name+".csv")
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
if not __debug__:
    raise RuntimeError("Run without -O so all numerical checks execute.")
manifest = rows("Review_Manifest.csv")
for r in manifest:
    f=root/r["path"]
    assert f.is_file() and f.stat().st_size == int(r["bytes"]) and sha(f)==r["sha256"], f
for f in [root/"README.md",*(root/"reports").glob("*.md")]:
    for dest in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding="utf-8")):
        if dest.startswith("http"):continue
        p=(f.parent/dest.split("#")[0]).resolve()
        assert p.is_relative_to(root) and p.is_file(),(f,dest)
for ext in ("pdf","png","svg"):
    assert len(list((root/"figures").glob("*/*."+ext)))==20
assert len(data("Physics_Equations"))==33 and len(data("Physics_Sources"))==26
for row in data("Equation_Code_Index"):
    assert sha(root/row["file"])==row["sha256"] and (root/row["evidence"]).is_file()
assert all((root/"data"/r["evidence"]).exists() for r in data("Multiscale_Parameter_Transfer_Manifest"))
ci=data("CI5")
assert len(ci)==5 and all(r['converged']=='True' for r in ci)
barrier=max(float(r['eV']) for r in ci)
assert abs(barrier-0.6633777543)<1e-8
md=[r for r in data('MD_Trajectory_Manifest') if r['stage']=='production']
assert len(md)==4 and sum(float(r['ps']) for r in md)==80
assert sum(float(r['ion_ps']) for r in md)==1920 and sum(int(r['hops']) for r in md)==0
a=data("Probe_Admission")
assert len(a)==171 and all(r['scalar']==r['field']=='True' for r in a)
g={int(r['step']):float(r['G']) for r in a if r['case']=='baseline' and r['axis']=='1' and r['law']=='vacancy'}
loss=1-g[8]/g[0]
assert .41<loss<.42
joint=data("Joint_Matched")
assert len(joint)==320 and all(r['field']==r['scalar']=='True' for r in joint)
wins=0
for j in range(64):
    group={r['id']:float(r['fine_G']) for r in joint if int(r['sample'])==j}
    assert len(group)==5
    wins+=max(group,key=group.get)=='9430'
assert wins==63
t=[r for r in data('Time_Margins') if r['quantity']=='t80']
assert len(t)==64 and all(float(r['gap'])<=float(r['movement']) for r in t)
b=data('Bayesian_Optimization_History')
assert len(b)==264 and len(data('BO_Reference'))==126
for j in range(4):
    best=[r['best_id'] for r in b if r['pool']==str(j) and r['round']=='10' and r['policy'] in ('coarse','hybrid','EI','heuristic')]
    assert len(best)==4 and len(set(best))==1
for r in data('Feedback_Improvement'):
    for stage,key in [('original','MAE'),('updated','new_MAE')]:
        a=[v for v in data('Feedback_Audit') if v['model']==r['model'] and v['variant']==stage]
        assert len(a)==len({v['id'] for v in a})==80
        mae=statistics.mean(abs(float(v['forecast'])-float(v['fine_G'])) for v in a)
        assert math.isclose(mae,float(r[key]),abs_tol=1e-9)
        print(r['model'],stage,"MAE %.7f"%mae)
book=json.loads(read('notebooks/Checkpoint23V_Review.ipynb'))
assert all(c['execution_count'] and all(v['output_type']!='error' for v in c['outputs']) for c in book['cells'] if c['cell_type']=='code')
print(f"PASS. Verified {len(manifest)} files, 20 figures and 33 equation groups.")
print(f"Barrier {barrier:.6f} eV, 80 ps production, phase-probe decrease {100*loss:.2f}%, V9430 led {wins}/64.")
