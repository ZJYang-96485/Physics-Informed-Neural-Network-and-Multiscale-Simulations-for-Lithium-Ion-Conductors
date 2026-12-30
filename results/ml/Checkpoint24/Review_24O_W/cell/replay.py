"""One-command full regeneration into a fresh directory, default single CPU thread."""
import os
from pathlib import Path
import argparse
for name in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[name]='1'
import predict,score,stress,decompose,verify
from records import HERE, digest, require

def run(books,legacy,kit,out,guard):
    require(not out.exists(),'Use a fresh cell output directory')
    predict.run(books,legacy,kit,out/'forecast',guard)
    score.run(books,kit,legacy,out/'forecast',out/'scores',guard)
    stress.run(books,kit,out,out/'checks',guard)
    decompose.run(books,kit,out,out/'decomposition',guard)
    verify.run(out,books,False)
    for sub in ['forecast','scores','checks','decomposition']:
        new=out/sub/'manifest.json'
        target=HERE/sub/'manifest.json'
        print('Rebuilt',sub,digest(new),'byte match' if target.exists() and digest(new)==digest(target) else 'check numerical equivalence')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ['books','legacy','kit','out']:
        p.add_argument('--'+field,type=Path,required=True)
    p.add_argument('--guard',action='store_true',help='Local metered coordinator only')
    run(**vars(p.parse_args()))
