"""Read-only optional check on the already extracted original, one sequential digest and three HDF5 channels."""
from pathlib import Path
import hashlib, json, sys
import h5py
import numpy as np

def main(root):
    if not __debug__: raise RuntimeError('Run without -O.')
    db=json.loads(Path(__file__).with_name('register.json').read_bytes())['ebsd']['source']
    native=root/db['source']
    compact=root/'results/ml/Checkpoint23/23S_Experimental_Assimilation_and_Physical_Parameterization/sources/Site5_Native_Orientation_Channels.npz'
    assert native.stat().st_size==db['raw_bytes']
    assert hashlib.sha256(compact.read_bytes()).hexdigest()==db['compact_sha256']
    with h5py.File(native,'r') as raw,np.load(compact,allow_pickle=False) as ref:
        h=raw['1/EBSD/Header']
        assert int(h['Phases/1/Space Group'][()].item())==db['phase']==166
        print('h5py',h5py.__version__,'numpy',np.__version__,'phase space group',db['phase'])
        for key,source in zip(('Euler','Phase','MAD'),db['source_fields']):
            actual=raw[source][()]
            if key!='Euler': actual=actual.ravel()
            assert actual.shape==ref[key].shape and actual.dtype==ref[key].dtype
            assert actual.tobytes()==ref[key].tobytes()
            print(source,actual.shape,actual.dtype,hashlib.sha256(actual.tobytes()).hexdigest(),flush=True)
    digest=hashlib.sha256()
    with native.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):
            digest.update(chunk)
    assert digest.hexdigest()==db['raw_sha256']
    print('verified native bytes',native.stat().st_size,digest.hexdigest())
if __name__=='__main__':
    main(Path(sys.argv[1]))
