"""24P MJ1 evidence I/O and deterministic settings."""
from pathlib import Path
import csv, hashlib, io, gzip, json, os, sys, contextlib
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np

HERE=Path(__file__).resolve().parent
DATA=HERE/'data'
T0,T1=240,900
TRAIN=(1,2,3,4)
HELD=(5,6,7,8)
STEPS=(28,32,36)
AMP={4:.175,8:1.75,12:1.1667,16:1.75,20:3.5,24:5.25,28:7.,32:8.75,36:10.5}
FULL=(12,16,20,24,28,32,36)
REGIMES={'all':dict(train=FULL,test=STEPS),'lower':dict(train=FULL[:-1],test=(36,))}
FORMS=('linear','quadratic')
MODELS=('area','sphere','electrical','kernel','be37','exp37')
COLS=('second','I_A','V_V','Q_Ah','T1_C','E_Wh')
PIN={'forecast/inputs.csv':'ad80d2e0e5d7896f62dbfd87f2c3e31dbe172623b0c0c68330196ee6e7787f09',
'forecast/basis.json':'e8500a8bc8f9e51fcb8e8169df5d098ca40c407bfa78b2c9f9597bc56c7cfd40',
'plan.json':'4716738a5e1603bbe57a2968cd9f9981271cefbdbd4ae12eb26fba0a17514f3e',
'forecast/controller.csv':'e39ceca6f84584c7dcb529b8eee34dc3aacfd5b1f1b4b41be00f08068a691306',
'forecast/predictions.npz':'1a2d46d89bee0265b23849a7b9b99d1bce5bdf1ae8b07d03085ddb25f5c06aeb',
'scores/per_case.csv':'eb04f82b28fcedfd4651eabb387179ee13015fd145c2bb0c2369da9ec1e91e77'}

def require(ok,message):
    if not ok:
        raise ValueError(message)

def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def payload(a):
    return hashlib.sha256(np.ascontiguousarray(a,dtype='<f8').tobytes()).hexdigest()

def encoded(obj):
    return (json.dumps(obj,allow_nan=False,indent=1,default=lambda x:x.tolist())+'\n').encode()

def read(p):
    return json.loads(Path(p).read_bytes())

def table(rows):
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return gzip.compress(f.getvalue().encode(),compresslevel=7,mtime=0)

def rows(p):
    opener=gzip.open if p.suffix=='.gz' else open
    with opener(p,'rt',encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def inputs(p):
    a=np.loadtxt(p,delimiter=',',skiprows=1)
    keys,starts=np.unique(a[:,0]*100+a[:,1],return_index=True)
    require(np.all(np.diff(starts)>0),'Unordered archive')
    return {(int(k)//100,int(k)%100):z[:,2:].copy() for k,z in zip(keys,np.split(a,starts[1:]),strict=True)}

def checked_legacy(base,name):
    path=base/'cell'/name
    require(sha(path)==PIN[name],name+' not the frozen 24O source')
    return path

def verify_folder(folder):
    records=read(folder/'manifest.json')
    for name,h in records.items():
        require(Path(name).name==name and sha(folder/name)==h,f'Changed payload {name}')
    return records

@contextlib.contextmanager
def budget():
    if not os.getenv('P24_LIVE'):
        yield
    else:
        sys.path.insert(0,os.environ['P24_LIVE'])
        import manage
        with manage.mutex():
            manage.check(int(os.environ['P24_PENDING']),bool(int(os.environ['P24_FINISH'])))
            yield

def commit(folder,items):
    # A complete directory is the stage checkpoint. Never replace sealed outputs.
    need=sum((len(blob)+4095)//4096*4096 for blob in items.values())+8192
    require(need<1_450_000,'Unexpected growth before stage write')
    require(not folder.exists(),'Sealed stage exists. Use fresh destination.')
    with budget():
        tmp=folder.with_name(f'.{folder.name}.{os.getpid()}.working')
        tmp.mkdir(parents=True)
        for name,data in items.items():
            require(Path(name).name==name,'Unsafe stage member')
            (tmp/name).write_bytes(data)
        (tmp/'manifest.json').write_bytes(encoded({name:sha(tmp/name) for name in items}))
        tmp.rename(folder)
    print(folder.name,'sealed',need,'allocated bytes, manifest',sha(folder/'manifest.json'),flush=True)
