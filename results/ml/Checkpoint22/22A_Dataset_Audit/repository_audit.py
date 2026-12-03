"""Read-only repository/data inspection and preservation baseline for CP22A."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,subprocess,shutil,time,zipfile
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
sys.dont_write_bytecode=True

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def event(name,**kw):
    with (OUT/'execution_log.jsonl').open('a') as f:f.write(json.dumps(dict(UTC=datetime.now(timezone.utc).isoformat(),event=name,**kw),default=str)+'\n')

def verify():
    baseline=json.loads((OUT/'preservation_baseline_v1.json').read_text());bad=[]
    for name,digest in baseline['files'].items():
        p=ROOT/name
        if not p.is_file() or sha(p)!=digest:bad.append(name)
    if bad:raise RuntimeError('Pre-existing files changed/unavailable: '+str(bad))
    return baseline

def baseline():
    p=OUT/'preservation_baseline_v1.json'
    if p.exists():return verify()
    now=datetime.now(timezone.utc).isoformat();names=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    names.update(str(p.relative_to(ROOT)) for p in (ROOT/'data').rglob('*') if p.is_file() and not any(x.startswith('.') for x in p.relative_to(ROOT/'data').parts))
    m=json.loads((ROOT/'results/ml/Checkpoint21/Checkpoint21_Artifact_Manifest.json').read_text());bad=[]
    for name,r in m['files'].items():
        f=ROOT/'results/ml/Checkpoint21'/name;names.add(str(f.relative_to(ROOT)))
        if not f.is_file() or sha(f)!=r['sha256']:bad.append(name)
    prefix=str(OUT.relative_to(ROOT))+'/';names={n for n in names if not n.startswith(prefix) and (ROOT/n).is_file()}
    result=dict(started_UTC=now,git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_status='clean before CP22A authoring',latest_commits=subprocess.check_output(['git','log','-6','--oneline'],cwd=ROOT,text=True),CP21_verified_artifacts=len(m['files']),CP21_mismatches=bad,disk_free_bytes=shutil.disk_usage(ROOT).free,files={n:sha(ROOT/n) for n in sorted(names)},constraints=dict(no_models=True,no_new_simulations=True,no_commit_push=True,all_outputs_under=str(OUT.relative_to(ROOT))))
    p.write_text(json.dumps(result,indent=2)+'\n');event('repository_baseline_frozen',old_files=len(names),CP21_mismatches=bad,git_HEAD=result['git_HEAD']);return result

def main():
    started=time.monotonic();b=baseline();rows=[];coverage=[]
    for directory in ['data','results']:
        for path in sorted((ROOT/directory).rglob('*.csv')):
            if OUT in path.parents or any(x in path.parts for x in ['.venv','third_party','__pycache__','.cache']):continue
            relative=str(path.relative_to(ROOT));record=dict(path=relative,bytes=path.stat().st_size,sha256=sha(path))
            try:
                d=pd.read_csv(path,low_memory=False);record.update(rows=len(d),columns=len(d.columns),column_names_json=json.dumps(list(d.columns)),inspection_status='parsed',is_model_output=any(x in relative for x in ['fold_predictions','fit_lineage','model_comparison','feature_importance','inner_selection','ensemble_inner','structure_metrics']))
                if relative.startswith('data/'):
                    for col in d:coverage.append(dict(path=relative,column=col,n_rows=len(d),nonmissing=int(d[col].notna().sum()),missing=int(d[col].isna().sum()),unique_nonmissing=int(d[col].nunique(dropna=True))))
            except Exception as e:record.update(inspection_status='parse_error',error=str(e))
            rows.append(record)
    pd.DataFrame(rows).to_csv(OUT/'repository_csv_inventory.csv',index=False);pd.DataFrame(coverage).to_csv(OUT/'existing_data_column_coverage.csv',index=False)
    archive=[]
    for path in sorted((ROOT/'data/raw').rglob('*.zip'))+sorted((ROOT/'results/ml/Checkpoint21/Data/sources').glob('*.zip')):
        if any(x in path.parts for x in ['.venv','third_party']):continue
        try:
            with zipfile.ZipFile(path) as z:archive.append(dict(path=str(path.relative_to(ROOT)),compressed_bytes=path.stat().st_size,members=len(z.infolist()),uncompressed_bytes=sum(i.file_size for i in z.infolist()),index_members=';'.join(n for n in z.namelist() if n.endswith(('.csv','.json'))),extracted=False))
        except Exception as e:archive.append(dict(path=str(path.relative_to(ROOT)),error=str(e)))
    pd.DataFrame(archive).to_csv(OUT/'existing_archive_inventory.csv',index=False)
    result=dict(status='complete',CSV_files=len(rows),data_csv_files=sum(r['path'].startswith('data/') for r in rows),parse_errors=sum(r['inspection_status']!='parsed' for r in rows),archives_inspected=len(archive),seconds=time.monotonic()-started,CP21_artifacts_verified=b['CP21_verified_artifacts']);(OUT/'repository_inspection_summary.json').write_text(json.dumps(result,indent=2)+'\n');event('repository_inspection_complete',**result);verify();print(json.dumps(result,indent=2))
if __name__=='__main__':main()
