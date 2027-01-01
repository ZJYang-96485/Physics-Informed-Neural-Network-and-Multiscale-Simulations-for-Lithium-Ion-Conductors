"""Read-only extraction from the pinned 2327 Parquet and 24O nominal predictions."""
from pathlib import Path
import hashlib, io, json, lzma, os, sys
import numpy as np

ROOT = Path(__file__).resolve().parent
MODELS = ('B','RC','sphereA','sphereV','coupled','m37','robin')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def make(parquet, nominal):
    import pyarrow as pa
    import pyarrow.parquet as pq
    pa.set_cpu_count(1)
    pa.set_io_thread_count(1)
    f = pq.ParquetFile(parquet)
    assert f.num_row_groups == 76 and f.metadata.num_rows == 1375794
    columns = ['timepoints [s]','currents [A]','voltages [V]']
    def block(g):
        tab = f.read_row_group(g,columns=columns,use_threads=False)
        return np.array([tab[k].to_numpy(zero_copy_only=False) for k in columns])
    arrays = {}
    with np.load(nominal,allow_pickle=False) as archive:
        data = {m:(archive[m],archive[m+'_offsets']) for m in MODELS}
        for p in range(24,37):
            g = 2*p+2
            pause = block(g-1)
            arrays[f'pre{p}'] = pause[:,pause[0]>=pause[0,-1]-5.]
            loaded = block(g)
            # Include pulse 24 loading for the 24 to 25 prior charge span only.
            arrays[f'load{p}'] = loaded
            arrays[f'zero{p}'] = block(g+1)[:,0]
            if p>24:
                arrays[f'fixed{p}'] = np.stack([y[o[p-1]:o[p-1]+loaded.shape[1]] for y,o in data.values()])
    stream = io.BytesIO()
    np.savez(stream,**{k:np.asarray(a,dtype='<f8') for k,a in arrays.items()})
    return lzma.compress(stream.getvalue(),preset=6)

if __name__=='__main__':
    assert __debug__ and len(sys.argv)==3
    plan = json.loads((ROOT/'plan.json').read_bytes())
    assert sha(Path(__file__)) == plan['code']['extract.py']
    a,b = map(Path,sys.argv[1:])
    for p,key in [(a,'parquet'),(a.with_suffix('.json'),'metadata'),(b,'nominal')]:
        assert sha(p) == plan['external'][key],p
    buf = make(a,b)
    dest = ROOT/'2327.npz.xz'
    print('2327 archive',len(buf),'bytes',hashlib.sha256(buf).hexdigest())
    if dest.exists():
        with np.load(io.BytesIO(lzma.decompress(buf)),allow_pickle=False) as left, \
             np.load(io.BytesIO(lzma.decompress(dest.read_bytes())),allow_pickle=False) as right:
            assert left.files==right.files and all(np.array_equal(left[k],right[k]) for k in left.files)
        print('All native arrays verified')
    else:
        sys.path.insert(0,os.environ['Q24_ROOT'])
        import manage
        assert dest.parent==manage.W/'experiment' and len(buf)<700*1024
        manage.put(dest,buf)
