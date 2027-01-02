"""Independent section and chemistry review checks using the published 24Q inputs."""
import csv
import gzip
import io
import math
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

for lib in ('OPENBLAS','OMP','MKL','NUMEXPR','BLIS'):
    os.environ[lib+'_NUM_THREADS']='1'
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parent


def encode(values,n):
    buf = io.StringIO()
    out = csv.writer(buf,lineterminator='\n')
    for row in values:
        out.writerow([format(float(x),f'.{n}f') if isinstance(x,(float,np.floating)) else x for x in row])
    return buf.getvalue()


def screening(q):
    groups = defaultdict(list)
    ids = set()
    with gzip.open(q/'materials/profiles.csv.gz','rt',encoding='utf8') as f:
        for r in csv.DictReader(f):
            v = list(map(float,r['from_first_eV'].split()))
            if abs(max(v)-min(v)-float(r['target_eV']))>=1e-6 or r['strict_directional_barrier_qualified']!='False':
                raise ValueError('Target definition')
            ids.add(r['trajectory_sha256'])
            groups[r['source_record_id'].split('_')[0]].append(r)
    names,features,target = [],[],[]
    for p,rows in sorted(groups.items()):
        ((comp,grp),) = {(r['normalized_composition'],r['spacegroup_symbol']) for r in rows}
        names.append(comp)
        features.append({**{k:float(v) for k,v in re.findall(r'([A-Z][a-z]?)([0-9.]+)',comp)},'sg_'+grp:1})
        target.append(np.mean([float(r['target_eV']) for r in rows]))
    names = np.array(names)
    y = np.array(target)
    if (len(ids),len(groups),len(set(names)))!=(1681,867,651):
        raise ValueError('Unexpected coverage')
    rows = [['fold','held_parents','held_compositions','median_MAE_eV','mean_MAE_eV','ridge_MAE_eV']]
    e = np.empty((len(y),3))
    for j,f in enumerate(np.array_split(np.random.default_rng(240901).permutation(np.unique(names)),5),1):
        b = np.isin(names,f)
        a = ~b
        cols = sorted({c for i in np.flatnonzero(a) for c in features[i]})
        x = np.array([[d.get(c,0.) for c in cols] for d in features])
        x -= x[a].mean(0)
        mu = y[a].mean()
        u = np.linalg.solve(x[a].T@x[a]+np.eye(len(cols)),x[a].T@(y[a]-mu))
        e[b,0] = abs(y[b]-np.median(y[a]))
        e[b,1] = abs(y[b]-mu)
        e[b,2] = abs(y[b]-(mu+x[b]@u))
        rows.append([j,b.sum(),len(f),*e[b].mean(0)])
    rows.append(['all',len(y),len(set(names)),*e.mean(0)])
    return encode(rows,6)


def solid(x,y,z):
    return ((np.abs(x)<2) & (np.abs(y)**2.4+np.abs(z)**2.4 < 1.94**2.4) &
            ~((np.abs(x)<1.5) & (y>-.25) & (np.abs(z)<.125)))


def seeds(key):
    rng = np.random.default_rng(key)
    z = []
    while len(z)<800:
        points = rng.uniform(-2,2,(800,3))
        z.extend(points[solid(*points.T)])
    return np.array(z[:800])


def profiles(cube,axis):
    # Independent 4-neighbour graphs on each section. Never connect across slices.
    a = np.moveaxis(cube,axis,0)
    index = np.arange(a.size,dtype=np.int32).reshape(a.shape)
    start,end = [],[]
    for t in (1,2):
        left = [slice(None)]*3
        right = left.copy()
        left[t],right[t] = slice(None,-1),slice(1,None)
        i,j = tuple(left),tuple(right)
        link = (a[i]>=0) & (a[i]==a[j])
        start.append(index[i][link])
        end.append(index[j][link])
    u,v = map(np.concatenate,(start,end))
    g = csr_matrix((np.ones(len(u),dtype=np.int8),(u,v)),shape=(a.size,a.size))
    labels = connected_components(g,directed=False)[1]
    sizes = np.bincount(labels[a.ravel()>=0])
    return sizes[sizes>=12]


def sections(q):
    sets = defaultdict(list)
    for r in csv.DictReader((q/'simulation/grains.csv').read_text(encoding='utf8').splitlines()):
        if int(r['placement'])==0:
            sets[int(r['parent'])].append([float(r['site_'+k+'_um']) for k in 'xyz'])
    if len(sets)!=8 or any(len(p)!=9 for p in sets.values()):
        raise ValueError('Wrong control')
    keys = ['q10','q25','q50','q75','q90']
    obs = next(x for x in csv.DictReader((q/'ebsd/stereology.csv').read_text(encoding='utf8').splitlines())
               if x['domain']=='observed 2D')
    rows = [['source','placement_px','normal','profiles',*[k+'_um' for k in keys]],
            ['Site 5','','observed',int(obs['observed_inner_grains']),*[float(obs[k]) for k in keys]]]
    for offset in [-.25,.25]:
        t = -2+.05*(np.arange(80)+.5+offset)
        inside = solid(*np.ix_(t,t,t))
        points = np.argwhere(inside)
        scale = np.array([.45,1,1])
        for name,samples in [('nine sites',list(sets.values()))]+[(str(seed),[seeds(seed)]) for seed in range(240700,240704)]:
            by_axis = [[],[],[]]
            for sites in samples:
                ids = cKDTree(np.asarray(sites)*scale).query(t[points]*scale,workers=1)[1]
                field = np.full(inside.shape,-1,dtype=np.int32)
                field[inside] = ids
                for axis,bag in enumerate(by_axis):
                    bag.extend(profiles(field,axis))
            for label,bag in zip(['x','y','z','pooled'],by_axis+[sum(by_axis,[])]):
                diam = .1*np.sqrt(np.asarray(bag)/np.pi)
                rows.append([name,offset,label,len(diam),*np.quantile(diam,[.1,.25,.5,.75,.9])])
    return encode(rows,5)


if __name__=='__main__':
    q = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'Review_24Q_W'
    for name,func in [('screen',screening),('sections',sections)]:
        if func(q)!=(ROOT/'data'/(name+'.csv')).read_text(encoding='utf8'):
            raise ValueError(name+' differs')
        print('PASS',name)
