"""Read the measured section without extracting the full archive. Numpy-only I/O."""
import os
for k in ('OMP','MKL','OPENBLAS','VECLIB','BLIS','NUMEXPR'):
    os.environ[k+'_NUM_THREADS']='1'
os.environ.update(GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0')
import sys,io,hashlib,json,subprocess
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
REV='c6d238e9e673965a8b028e5a1d8188564b5eda97'
NAME='results/ml/Checkpoint24/Review_24F/figures/data/06_Section.npz'
S='results/ml/Checkpoint23/23S_Experimental_Assimilation_and_Physical_Parameterization'
Z={ # zero-based row, column, size, grain IDs, orientation donors
    'original': (102,286,16,[26712,30428],[37081,34695]),
    'near':     (143,264,16,[34695,37081],[30428,26712]),
    'balanced': (129,511,14,[30803,36205],[36205,30803]),
    'triple':   (38,273,8,[9918,10523,11906],[10523,9918,11906])
}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def fhash(file):
    return digest(Path(file).read_bytes())
def save(path,data):
    if not isinstance(data,bytes):
        data=(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=1)+'\n').encode()
    if 'Q24_ROOT' in os.environ:
        sys.path.insert(0,os.environ['Q24_ROOT'])
        import manage
        manage.put(path,data)
    else:
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open('xb') as fp: fp.write(data)
def section_bytes(archive):
    if archive.is_file():
        raw=archive.read_bytes()
    else:
        raw=subprocess.check_output(['git','-C',str(archive),'cat-file','blob',REV+':'+NAME])
    require(digest(raw)=='ead9588f53cf97cd2d8d3024bc7b72c10423d57a501cb2e4ab9f6c4b5b6e81e8','24F digest')
    return raw
def census(g,width):
    k=np.pad((g==0).astype(int),((1,0),(1,0))).cumsum(0).cumsum(1)
    w=width
    full=(k[w:,w:]-k[:-w,w:]-k[w:,:-w]+k[:-w,:-w])==0
    rows=[]
    for y,x in np.argwhere(full).tolist():
        ids,n=np.unique(g[y:y+w,x:x+w],return_counts=True)
        if len(ids)<2: continue
        d=(y-102)**2+(x-286)**2
        eq=[int(v) for v in np.unique(n) if (n==v).sum()>=2]
        rows.append((d,y,x,len(ids),int(n.min()),max(eq,default=0),list(map(int,ids)),list(map(int,n))))
    return sorted(rows)
def collect(archive):
    raw=section_bytes(archive)
    original=np.load(io.BytesIO(raw),allow_pickle=False)
    fs=['data/EBSD_Full_Field.npz','sources/Site5_Native_Orientation_Channels.npz',
        'sources/Site5_Orientation_Provenance.json','scripts/ebsd23s.py']
    root=archive/S
    z,t=[np.load(root/f,allow_pickle=False) for f in fs[:2]]
    meta=json.loads((root/fs[2]).read_bytes())
    hashes={S+'/'+f:fhash(root/f) for f in fs}
    require(hashes[S+'/'+fs[1]]==meta['compact_sha256'],'Euler hash')
    g=z['grains']
    e=t['Euler'].reshape(*g.shape,3)
    mad=t['MAD'].reshape(g.shape)
    require(np.array_equal(t['Phase'].reshape(g.shape),z['phase']),'phase')
    require(np.allclose(z['pixel_pitch_yx_um'],.05),'pitch')
    inventory={}
    first4=set(Z['original'][3]+Z['near'][3])
    for w in [16,15,14,8]:
        allrows=census(g,w)
        disjoint=[r for r in allrows if not set(r[6])&first4]
        eq=[r for r in disjoint if r[5]>=w*w//5]
        triple=[r for r in disjoint if r[3]==3 and r[4]>=w*w//12 and r[5]>=w*w//12]
        inventory[str(w)]=[len(allrows),len(disjoint),len(eq),len(triple)]
        if w==16:
            near=[r for r in allrows if (abs(r[1]-102)>=16 or abs(r[2]-286)>=16) and r[4]>=8]
            require(tuple(near[0][1:3])==Z['near'][:2],'near')
        if w in (16,15): require(not eq,'larger balanced')
        if w==14: require(tuple(eq[0][1:3])==Z['balanced'][:2],'balanced')
        if w==8: require(tuple(triple[0][1:3])==Z['triple'][:2],'triple')
    data={}
    for key,(y,x,w,ids,_) in Z.items():
        s=np.s_[y:y+w,x:x+w]
        require(np.all(z['phase'][s]==1) and np.array_equal(np.unique(g[s]),ids),'labels')
        data[key]=g[s].T
        data[key+'_euler']=e[s].transpose(1,0,2)
        data[key+'_mad']=mad[s].T
        for i in ids:
            data[str(i)+'_R']=z['orientation'][i]
            data[str(i)+'_native']=np.c_[e[g==i],mad[g==i]]
    require(np.array_equal(data['original'],original['grain']),'raster axes')
    require(np.array_equal(np.stack([data[str(i)+'_R'] for i in Z['original'][3]]),original['rotations']),'rotation copy')
    angle=data['original_euler']
    s=np.sin(angle[:,:,1])
    pole=np.stack((np.sin(angle[:,:,0])*s,-np.cos(angle[:,:,0])*s,np.cos(angle[:,:,1])),axis=2)
    require(np.max(abs(pole-original['axes']))<2e-7,'native poles')
    provenance=dict(source_sha256=hashes,commit=REV,section=NAME,section_sha256=digest(raw),
        native_sha256=meta['raw_sha256'],native_sha_source='23S provenance receipt only',
        specimen=meta['specimen'],counts='all multigrain, excluding first four grain IDs, equal pair >= floor(N/5) each, triple with min >= floor(N/12) & such an equal pair',census=inventory)
    return data,provenance
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path)
    p.add_argument('--create',action='store_true')
    args=p.parse_args()
    d,receipt=collect(args.archive)
    print(json.dumps(receipt['census']))
    if args.create:
        b=io.BytesIO()
        np.savez_compressed(b,**d)
        save(HERE/'site.npz',b.getvalue())
        save(HERE/'sources.json',receipt)
    else:
        require(receipt==json.loads((HERE/'sources.json').read_bytes()),'sources')
        with np.load(HERE/'site.npz',allow_pickle=False) as ref:
            require(set(ref.files)==set(d) and all(np.array_equal(ref[k],v) for k,v in d.items()),'source data')
        print('Site 5 measured inputs regenerated exactly.')

