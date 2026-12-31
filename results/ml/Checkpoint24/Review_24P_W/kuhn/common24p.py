"""Kuhn 2327 review helpers. Writes require the 24P live coordinator."""
from pathlib import Path
import csv,hashlib,json,io,gzip,sys,os
import numpy as np

HERE=Path(__file__).resolve().parent
PLAN='465797991562d37f17d22904706b61c97996f2f0fd760e04905037550067c6f8'
NATIVE='8692c4acc8cd7235ae3138f85622356866cddaa85bd352e9b10fc747444ad190'
META='57d9f53fe2574188b575b56fdda09ac7dbe971b41e16655f287fe2a363eef9c7'
O24='2d8f393ea52d0f874c6a6500f3a568d468e886bcf0fd3f5bde44f49df3a2c925'
N24='aa8e4f5fb859760dac535d1bebff854ef742c86f3d2e4ac56d8f474f15e909fb'
RECEIPT='4911e5c4d5dbd6516bfeaf6d50a830627020f2cbd0994ea1075b4df3acb52e64'
FIELDS=('indices','timepoints [s]','currents [A]','voltages [V]','T [°C]','Command')
PICKS=(10,25,26,27,36)
PHYS=('sphereA','sphereV','m37','robin','coupled')
MATCHED=('B','RC',*PHYS)
BLOCKS=dict(fit=(1,18),diagnostic=(19,24),evaluation=(25,36),higher=(25,26),lower=(27,36))

def require(ok,msg):
    if not ok:raise ValueError(msg)

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def h(data):return hashlib.sha256(data).hexdigest()

def read(path):return json.loads(Path(path).read_bytes())

def jsonbytes(d):
    return (json.dumps(d,default=lambda x:x.tolist(),sort_keys=True,allow_nan=False,indent=1)+'\n').encode()

def table(rows,digits='.13g',compress=True):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    require(rows and keys,'empty table')
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=keys,lineterminator='\n')
    w.writeheader()
    for row in rows:
        line={}
        for k,v in row.items():
            if isinstance(v,(np.floating,float)):
                require(np.isfinite(v),'nonfinite field '+k)
                v=format(v,digits)
            line[k]=v
        w.writerow(line)
    b=buf.getvalue().encode()
    return gzip.compress(b,compresslevel=6,mtime=0) if compress else b

def check_inputs(file,O,N):
    for p,d in [(HERE/'PLAN.md',PLAN),(file,NATIVE),(file.with_suffix('.json'),META),
                (O/'SHA256SUMS.txt',O24),(N/'SHA256SUMS.txt',N24),(O/'electrode/receipt.json',RECEIPT)]:
        require(sha(p)==d,'input identity '+p.name)
    for root,keys in [(O,('physics/','electrode/','scoring/','lock.json')),
                      (N,('solver/','electrode/lineage.','numerics/model.json'))]:
        for line in (root/'SHA256SUMS.txt').read_text('utf8').splitlines():
            key=line[66:]
            if key.startswith(keys):
                require(sha(root/key)==line[:64],'archived member '+key)
    require(__debug__,'disable Python optimization')
    os.environ.update(N24_ROOT=str(N),O24_STORE=str(O/'physics/solutions'))
    sys.path[:0]=[str(O/'electrode'),str(O/'scoring')]

def check_stage(stage):
    md=read(HERE/(stage+'.json'))
    for k,d in md['payload'].items():
        require(sha(HERE/k)==d,'changed '+k)
    return md

def emit(stage,products,stats,check=False):
    import datetime
    seals={k:h(b) for k,b in products.items()}
    info=dict(stats=stats,payload=seals,plan_sha256=PLAN)
    info=json.loads(jsonbytes(info))
    status=stage+'.json'
    if check or (HERE/status).is_file():
        prior=check_stage(stage)
        prior.pop('utc')
        require(prior==info,'stage replay differs '+stage)
        print('Verified',stage,'all payloads match')
        return
    info['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    products[status]=jsonbytes(info)
    sys.path.insert(0,os.environ['P24_LIVE'])
    import manage
    require(HERE==manage.W24/'kuhn','unexpected output path')
    with manage.mutex():
        snap=manage.check(int(os.environ['P24_PENDING']),os.environ['P24_FINISH']=='1')
        used=sum((p.stat().st_size+4095)//4096*4096 for p in HERE.iterdir() if p.is_file())
        size=sum((len(v)+4095)//4096*4096 for v in products.values())
        require(used+size<=int(1.74*2**20),'kuhn allocation %d + %d'%(used,size))
        for key,b in products.items():
            dest=HERE/key
            if dest.is_file():
                require(sha(dest)==h(b),'incompatible partial '+key)
                continue
            temp=HERE/(key+'.'+str(os.getpid())+'.part')
            with temp.open('xb')as out:out.write(b)
            os.replace(temp,dest)
        print('Checkpoint',stage,'allocated bytes',size,'total',used+size)
    check_stage(stage)

