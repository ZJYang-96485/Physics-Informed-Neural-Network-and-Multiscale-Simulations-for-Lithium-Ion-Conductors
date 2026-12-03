"""One isolated CP22B solver call;input manifest determines all physical data."""
import sys,json,time,resource,traceback
sys.dont_write_bytecode=True
import pandas as pd,numpy as np
from pathlib import Path
from preflight import OUT,ROOT,B,sha
from study_common import load_roi,mask_for,mask_hash,fvm

def main():
    case_id=sys.argv[1];output=Path(sys.argv[2]);start=time.monotonic();protocol=json.loads((OUT/'RVE_protocol_v1.json').read_text());manifest=pd.read_csv(OUT/'case_manifest.csv');matches=manifest[manifest.case_id==case_id];assert len(matches)==1;row=matches.iloc[0].to_dict()
    try:
        assert sha(B/'pore_fvm.py')==protocol['existing_solver_sha256']
        assert sha(ROOT/row['source_file'])==row['source_sha256']
        size=int(row['size_vox']);origin=[int(row[k]) for k in ['origin_z','origin_y','origin_x']];a=load_roi(ROOT/row['source_file'],origin,size);mask=mask_for(a,row['scenario']);assert mask_hash(mask)==row['mask_sha256'];assert not np.any(mask&(a==1))
        result=fvm.solve(mask.astype(float),int(row['axis_zyx']),row['side_bc'],rtol=protocol['numerical']['CG_rtol'],maxiter=3000,max_seconds=90,max_unknowns=1_500_000)
        payload={**row,**result,'worker_wall_seconds':time.monotonic()-start,'worker_peak_RSS_bytes':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)*(1 if sys.platform=='darwin' else 1024),'solver_path':protocol['existing_solver_path'],'solver_sha256':protocol['existing_solver_sha256']}
    except Exception as e:payload=dict(**row,status='worker_exception',accepted=False,error=str(e),traceback=traceback.format_exc(),worker_wall_seconds=time.monotonic()-start)
    tmp=output.with_suffix('.tmp');tmp.write_text(json.dumps(payload,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x)+'\n');tmp.replace(output)
    return 0 if payload.get('status')!='worker_exception' else 1
if __name__=='__main__':sys.exit(main())
