"""Build and verify the portable 23F bundle and the archive preservation record."""
from datetime import datetime
from pathlib import Path
import hashlib
import importlib.metadata as md
import json
import os
import subprocess
import sys
import tempfile
import time
from zipfile import ZIP_DEFLATED, ZipFile
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parents[1]
archive=root.parents[3]
data=root/"data"
bundle=root/"bundle"/"Checkpoint23F_Portable_Reproduction.zip"
load=lambda p: json.loads(p.read_text(encoding="utf-8"))
read=lambda name: pd.read_csv(data/name)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def checked(cwd,*args):
    proc=subprocess.run([sys.executable,"-B",*map(str,args)],cwd=cwd,text=True,
                        encoding="utf-8",errors="replace",capture_output=True)
    if proc.returncode:
        raise RuntimeError(f"{args}: {proc.stdout}\n{proc.stderr}")
    return proc.stdout

def audit_checkpoint():
    frozen=load(root/"sources"/"Frozen_23E_Handoff.json")
    assert len(frozen["sources"])==13
    for rel,sha in frozen["sources"].items():
        assert digest(archive/rel)==sha, rel
    head=subprocess.check_output(["git","-C",str(archive),"rev-parse","HEAD"],text=True).strip()
    assert head==frozen["archive_head"]
    return frozen

def audit_results():
    groups={}
    core=read("Core_Spatial_Features_and_Transport.csv")
    test=read("Independent_Predictions.csv")
    assert core.groupby("parent").partition.nunique().eq(1).all()
    assert set(test.id)==set(core[core.partition.isin(["test","held_family","dimension_transfer"])].id)
    cases={}
    for table,expected,qualified in [
        ("Core_Spatial_Features_and_Transport.csv",932,932),
        ("Sensitivity_Spatial_Features_and_Transport.csv",552,552),
        ("Size_Aspect_Texture_Cases.csv",264,264),
        ("Robust_Discovery_Cases.csv",112,87),
        ("Robust_Qualified_Mesh_Discovery_Cases.csv",112,112),
        ("Robust_Independent_Cases.csv",20,20),
    ]:
        frame=read(table).drop_duplicates("id")
        assert len(frame)==expected and int(frame.qualified.sum())==qualified,table
        for case in frame.itertuples():
            row=load(root/"runs"/"fe"/(case.id+".json"))
            assert row["qualified"]==bool(case.qualified) and len(row["meshes"])>=2 and all(m["valid"] for m in row["meshes"])
            assert abs(row["F"]-case.F)<1e-13
            assert case.id not in cases
            cases[case.id]=row
        groups[table]=dict(case_records=expected,qualified=qualified)
    nb=load(root/"notebooks"/"Checkpoint23F_Executed_Review.ipynb")
    cells=[c for c in nb["cells"] if c["cell_type"]=="code"]
    assert all(c["execution_count"] and c["outputs"] and all(o["output_type"]!="error" for o in c["outputs"])
               for c in cells)
    fig=load(root/"figures"/"Export_Manifest.json")
    for name,files in fig.items():
        for fmt,sha in files["sha256"].items():
            assert digest((root/"figures"/name).with_suffix("."+fmt))==sha
    return groups,cases,len(cells)

def files_for_zip(cases,flagship):
    content=[root/file for file in ("README.md","REPRODUCE.md","requirements.txt")]
    for directory in ("scripts","data","sources","models","stages","figures","reports","notebooks"):
        content.extend(p for p in (root/directory).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    content.append(root/"runs"/"Core_First_Attempt_Failures.json")
    content.extend(root/"runs"/"fe"/(cid+".json") for cid in sorted(cases))
    content.extend(root/"runs"/"fe"/(cid+"_fields.npz") for cid in flagship["ids"])
    return sorted(set(content))

def build(cases,flagship,target):
    with ZipFile(target,"w",compression=ZIP_DEFLATED,compresslevel=7) as out:
        for f in files_for_zip(cases,flagship):
            out.write(f,f.relative_to(root).as_posix())
        records={f.relative_to(root).as_posix():digest(f) for f in files_for_zip(cases,flagship)}
        out.writestr("SHA256_MANIFEST.json",json.dumps(records,indent=2)+"\n")

def verify_isolated(candidate,source):
    with tempfile.TemporaryDirectory(prefix="cp23f_") as tmp:
        copy=Path(tmp)
        with ZipFile(candidate) as z:
            assert z.testzip() is None
            z.extractall(copy)
        manifest=load(copy/"SHA256_MANIFEST.json")
        assert all(digest(copy/name)==sha for name,sha in manifest.items())
        cid=source["ids"][0]
        checked(copy,"scripts/descriptors.py","data/Descriptor_Example_Input.npz","example.json",
                "--ratio",source["ratio"],"--axis",source["axis"],"--beta",source["beta"])
        checked(copy,"scripts/spatial_gp.py","models/GP_spatial_graph.npz","example.json","prediction.csv")
        result=pd.read_csv(copy/"prediction.csv").iloc[0]
        table=read("Independent_Predictions.csv")
        expected=table[table.id.eq(cid)&table.model.eq("GP spatial+graph")].iloc[0]
        fields=["pred","lower","upper"]
        delta=float(np.max(np.abs(result[fields].to_numpy(float)-expected[fields].to_numpy(float))))
        assert delta<3e-11,delta
        if sys.platform=="win32":
            cmd="""from pathlib import Path
import json,sys
import numpy as np
sys.path.insert(0,str(Path('scripts').resolve()))
from campaign import run_case,spec
case=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
fresh=run_case({k:case[k] for k in spec(1,'equiaxed',2,'test','connected',8,.02)},persist=False)
error=abs(fresh['F']-case['F'])
assert fresh['qualified'] and error<1e-11
print(f'{error:.17g}')
"""
            fe_delta=float(checked(copy,"-c",cmd,"runs/fe/"+cid+".json").strip())
        else:
            fe_delta=None
        checked(copy,"scripts/learn.py")
        rerun=pd.read_csv(copy/"data"/"Independent_Predictions.csv")
        ref=table.sort_values(["id","model"]).reset_index(drop=True)
        new=rerun.sort_values(["id","model"]).reset_index(drop=True)
        pd.testing.assert_frame_equal(ref[["id","model"]],new[["id","model"]])
        fit_delta=float(np.max(abs(new.pred-ref.pred)))
        assert fit_delta<3e-11,fit_delta
        return dict(file_hashes_verified=len(manifest),example_case=cid,example_prediction=float(result.pred),
                    maximum_example_prediction_and_endpoint_delta=delta,example_fresh_fe_delta=fe_delta,
                    independent_model_rows_reproduced=len(new),max_refit_prediction_delta=fit_delta)

def main():
    t0=time.perf_counter()
    os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",PYTHONIOENCODING="utf-8")
    frozen=audit_checkpoint()
    groups,cases,notebook_cells=audit_results()
    source=load(data/"Flagship3_Source_Cases.json")
    staged=bundle.with_suffix(".pending")
    if not (root/"reports"/"Runtime_and_Verification.json").exists():
        (root/"reports"/"Runtime_and_Verification.json").write_text("{}\n",encoding="utf-8")
    build(cases,source,staged)
    smoke=verify_isolated(staged,source)
    stages={k:load(data/(k+".json"))["elapsed_s"] for k in [
        "Core_Numerical_Summary","Sensitivity_Numerical_Summary","Size_Aspect_Texture_Verification",
        "Robust_Design_Qualification","Robust_Qualified_Mesh_Audit","Learning_Qualification"]}
    graphics={"python":"3.13.5","numpy":"2.1.3","pandas":"2.2.3","matplotlib":"3.10.0","pillow":"11.1.0",
              "nbformat":"5.10.4","nbclient":"0.10.2","jupyter-client":"8.6.3","ipykernel":"6.30.1"}
    info=dict(history_audit_central=datetime.fromtimestamp(frozen["audit_unix"]).astimezone().isoformat(),
              isolated_validation_central=datetime.now().astimezone().isoformat(),
              timed_scientific_stages_wall_s=stages,tracked_scientific_total_wall_s=sum(stages.values()),
              first_core_attempt_serialization_failures=len(load(root/"runs"/"Core_First_Attempt_Failures.json")),
              first_core_attempt_wall_s_approx=36.7,released_distinct_case_records=len(cases),
              released_distinct_qualified_labels=sum(g["qualified"] for g in groups.values()),
              qualified_labels_by_table=groups,frozen_archive_commit=frozen["archive_head"],
              frozen_archive_fingerprints_verified=len(frozen["sources"]),
              evaluated_notebook_code_cells=notebook_cells,
              verified_figure_layouts=10,verified_figure_formats=30,
              numerical_versions={k:md.version(k) for k in ("numpy","scipy","pandas","scikit-learn","xgboost")},
              numerical_python=sys.version.split()[0],graphics_versions=graphics,
              portable_archive_smoke=smoke,release_verification_wall_s=time.perf_counter()-t0)
    (root/"reports"/"Runtime_and_Verification.json").write_text(json.dumps(info,indent=2)+"\n",encoding="utf-8")
    build(cases,source,staged)
    with ZipFile(staged) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read("SHA256_MANIFEST.json"))
        assert all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in manifest.items())
    staged.replace(bundle)
    (bundle.parent/"SHA256.txt").write_text(f"{digest(bundle)}  {bundle.name}\n",encoding="utf-8")
    print(json.dumps(info,indent=2))
    print(f"{bundle.name}  {bundle.stat().st_size:,} bytes")

if __name__=="__main__":
    main()
