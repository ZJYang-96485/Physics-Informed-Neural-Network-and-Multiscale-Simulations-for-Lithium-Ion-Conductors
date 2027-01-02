"""Retrospective DFT-table diagnostic. Target = mean sampled energy span per parent."""
import argparse,csv,gzip,hashlib,json,os,re
from pathlib import Path
from collections import defaultdict
for k in ['OMP','OPENBLAS','MKL','BLIS','NUMEXPR']:
    os.environ[k+'_NUM_THREADS']='1'
import numpy as np

def run(root):
    if not __debug__:raise ValueError('Use ordinary Python')
    spec=json.loads((Path(__file__).resolve().parents[1]/'inputs.json').read_text(encoding='utf8'))
    file='materials/profiles.csv.gz'
    if hashlib.sha256((root/file).read_bytes()).hexdigest()!=spec['screen_sha256'][file]:
        raise ValueError('24Q profile bytes do not match')
    with gzip.open(root/file,'rt',encoding='utf8') as f:rows=list(csv.DictReader(f))
    assert len(rows)==1681 and len(set(z['trajectory_sha256'] for z in rows))==1681
    groups=defaultdict(list)
    for z in rows:
        key=z['source_record_id'].split('_',1)[0]
        groups[key].append(z)
        profile=np.array(z['from_first_eV'].split(),dtype=float)
        assert abs(np.ptp(profile)-float(z['target_eV']))<1e-6
    features=[];names=[];means=[]
    for key,records in sorted(groups.items()):
        meta={(z['normalized_composition'],z['spacegroup_symbol']) for z in records}
        assert len(meta)==1
        comp,sg=meta.pop()
        x={}
        for part in comp.split():
            k,v=re.fullmatch(r'([A-Z][a-z]?)([0-9.]+)',part).groups()
            x[k]=float(v)
        assert abs(sum(x.values())-1)<1e-5
        names.append(comp)
        x['sg_'+sg]=1.
        features.append(x)
        means.append(np.mean([float(z['target_eV']) for z in records]))
    names=np.array(names);y=np.array(means);forms=np.unique(names)
    assert len(y)==867 and len(forms)==651
    folds=np.array_split(np.random.default_rng(240901).permutation(forms),5)
    # Each parent counts once. All polymorphs with the same recorded composition stay together.
    predictions=np.full((3,len(y)),np.nan)
    print('fold,held_parents,held_compositions,median_MAE_eV,mean_MAE_eV,ridge_MAE_eV')
    for i,hold in enumerate(folds):
        b=np.isin(names,hold);a=~b
        assert set(names[b]).isdisjoint(names[a])
        cols=sorted({k for j in np.flatnonzero(a) for k in features[j]})
        x=np.array([[r.get(k,0.) for k in cols] for r in features])
        x=x-x[a].mean(0)
        mu=y[a].mean()
        w=np.linalg.solve(x[a].T@x[a]+np.eye(len(cols)),x[a].T@(y[a]-mu))
        predictions[0,b]=np.median(y[a]);predictions[1,b]=mu;predictions[2,b]=mu+x[b]@w
        err=np.abs(predictions[:,b]-y[b]).mean(1)
        print(i+1,int(b.sum()),len(hold),*['%.6f'%v for v in err],sep=',')
    assert np.isfinite(predictions).all()
    print('overall',len(y),len(forms),*['%.6f'%v for v in abs(predictions-y).mean(1)],sep=',')
    print('Direction-qualified records',sum(x['strict_directional_barrier_qualified']=='True' for x in rows),'of',len(rows))
    print('Only sampled energy spans are predicted. No diffusion coefficient is inferred.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--review',type=Path,required=True)
    run(p.parse_args().review.resolve())
