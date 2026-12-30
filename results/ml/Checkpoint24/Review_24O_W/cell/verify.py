"""Read-only independent 3C replay. Uses no production reader, controller or scorer."""
import argparse, csv, hashlib, json, math, re, statistics, zipfile
from pathlib import Path
import numpy as np

def require(test,reason):
    if not test:
        raise ValueError(reason)

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def rows(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def verify_tables(root,review):
    for part in ['forecast','scores']:
        folder=root/part
        for name,h in read(folder/'manifest.json').items():
            require(Path(name).name==name,'Unsafe filename')
            if review and not (folder/name).exists() and name in ('predictions.npz','reference.npy'):
                continue
            require(sha(folder/name)==h,name)
    require(read(root/'scores/receipt.json')['locked_forecasts']==sha(root/'forecast/manifest.json'),'Changed forecast')
    ctrl=rows(root/'forecast/controller.csv')
    results=rows(root/'scores/per_case.csv')
    require(len(ctrl)==len(results)==204 and all(x['sha256']==x['trash_suffix_sha256'] for x in ctrl),'Forecast count')
    require({x['id'] for x in ctrl}=={x['id'] for x in results},'Index mismatch')
    for r in results:
        terms=['signed_before_mAh','signed_timing_mAh','signed_decay_mAh','residual_mAh']
        total=sum(float(r[k]) for k in terms)
        require(abs(total-float(r['Q_error_mAh']))<1e-8,'Counter accounting')
        require(bool(r['taper_MAE_A'])==(r['step']!='28'),'Incorrect censoring')
        if r['aligned_taper_MAE_A']:
            q=sum(float(r[k]) for k in ('signed_before_mAh','aligned_decay_mAh','aligned_timing_mAh','residual_mAh'))
            require(abs(total-q)<1e-8,'Aligned accounting')
    rng=np.random.default_rng(240301)
    ix=rng.integers(0,4,size=(10000,4))
    for contrast in rows(root/'scores/paired.csv'):
        metric=contrast['metric']
        subset=[r for r in results if r['step']==contrast['step'] and r['regime']==contrast['regime']
                and r['variant']=='main' and r[metric]]
        def errors(m):
            return np.array([float(r[metric]) for r in sorted(subset,key=lambda row:row['cell']) if r['model']==m])
        diff=errors(contrast['reference'])-errors('be37')
        require(len(diff)==int(contrast['n']),'Bootstrap coverage')
        if len(diff):
            vals=np.percentile(np.mean(diff[ix],axis=1),[2.5,97.5])
            require(np.allclose(vals,[float(contrast[k]) for k in ['lo','hi']],rtol=1e-12,atol=1e-12),'Bootstrap discrepancy')
    print('204 forecast checks, charge and censor ledgers, paired whole-cell intervals passed.')
    return ctrl,results

def independent_native(book):
    """Locate final CCCV block via B column and match T1 using A and date only."""
    require(sha(book)=='bbd391fd7e5341969caf964b15b9cb2aeab5292e647c5cc13c30d909beff0b2f','Incorrect Cell 5 workbook')
    cells=re.compile(rb'<c r="([A-Z]+)\d+"[^>]*><v>([^<]+)</v>')
    def stream(z,idx):
        with z.open('xl/worksheets/sheet%d.xml'%idx) as f:
            carry=b''
            while block:=f.read(524288):
                parts=(carry+block).split(b'<row ')
                carry=parts[-1]
                for item in parts[:-1]:
                    if b'</row>' in item:
                        yield item.split(b'</row>')[0]
            if b'</row>' in carry:
                yield carry.split(b'</row>')[0]
    with zipfile.ZipFile(book) as z:
        texts=re.findall(rb'<t[^>]*>([^<]*)</t>',z.read('xl/sharedStrings.xml'))
        label=str(texts.index(b'CCCV Chg')).encode()
        test=re.compile(rb'<c r="B\d+"[^>]*><v>'+label+rb'</v>')
        active=False
        source={}
        for row in stream(z,5):
            if not test.search(row):
                active=False
                continue
            if not active:
                source={}
                active=True
            entry=dict(cells.findall(row))
            h,m,s=map(int,texts[int(entry[b'C'])].split(b':'))
            t=h*3600+m*60+s
            if t<=900:
                source[t]=(entry[b'A'],entry[b'I'],float(entry[b'E']),float(entry[b'F']),float(entry[b'G']))
        require(sorted(source)==list(range(901)) and abs(source[0][2]-10.5)<.01,'Wrong step selected')
        keep={r[0]:r[1] for r in source.values()}
        temperature={}
        for row in stream(z,9):
            match=re.search(rb'<c r="A\d+"[^>]*><v>(\d+)</v>',row)
            if match and match[1] in keep:
                entry=dict(cells.findall(row))
                if entry[b'B']==keep[match[1]]:
                    temperature[match[1]]=float(entry[b'C'])
    require(len(temperature)==901,'Temperature coverage')
    return [(*source[t][2:],temperature[source[t][0]]) for t in range(901)]

def replay(prefix,cal,ref,mode):
    """Alternative state integrator and bisection for the frozen one-second law."""
    require(len(prefix)==241,'Replay must only receive 241 samples')
    def voltage(coef,i,q,t):
        a,b,c,d,e,f=coef[:6]
        x=q/3.
        u=np.interp(1000*q,np.arange(3001),ref)
        return float(u+a+b*x+c*i*(1-x)+d*i*x+e*math.asinh(i/3.5)+f*(t-25))
    bias=statistics.median([v-voltage(cal['fits']['area']['beta'],i,q-prefix[0][2],t)
                            for i,v,q,t in prefix[180:]])
    beta=cal['fits']['be37']['beta']
    weights=np.asarray(mode['weights'][0])
    tau=np.asarray(mode['tau'])
    states=np.zeros_like(tau)
    for left,right in zip(prefix,prefix[1:]):
        states+=(.5*(left[0]+right[0])-states)/(1.+tau)
    i,v,q,t=prefix[-1]
    q-=prefix[0][2]
    start=q
    energy=0.
    a,b,k=cal['thermal']
    series=[[i,v,0.,t,0.]]
    for time in range(241,901):
        def advance(new_i):
            mid=.5*(new_i+i)
            new_states=states+(mid-states)/(1.+tau)
            new_q=q+mid/3600.
            eq=25+(a*mid*mid+b*mid)/k
            new_t=eq+(t-eq)*math.exp(-k)
            new_v=voltage(beta,new_i,new_q,new_t)+bias+beta[6]*float(weights@new_states)
            return new_v,new_q,new_t,new_states
        low,high=0.,10.5
        if advance(high)[0]>4.2:
            require(advance(low)[0]<4.2,'Unbracketed replay')
            for _ in range(47):
                mid=.5*(low+high)
                if advance(mid)[0]>4.2:
                    high=mid
                else:
                    low=mid
        new_v,q,t,states=advance(high)
        require(high>.175,'Unexpected early stop')
        energy+=(i*v+high*new_v)/7200
        i,v=high,new_v
        series.append([i,v,q-start,t,energy])
    return np.array(series),bias

def run(root,books,review):
    ctrl,results=verify_tables(root,review)
    if books is None:
        return
    y=independent_native(books/'Cell5_Initial.xlsx')
    onset=next(t for t,r in enumerate(y) if r[1]>=4.1995)
    ref=np.load(root/'forecast/reference.npy',allow_pickle=False)
    mode=read(root/'forecast/basis.json')['be37']
    cal=read(root/'forecast/fits.json')
    for regime in ['all','lower']:
        identifier=regime+'_c5s36_be37_main'
        summary=next(x for x in ctrl if x['id']==identifier)
        saved=next(x for x in results if x['id']==identifier)
        pred,bias=replay(y[:241],cal[regime],ref,mode)
        require(abs(bias*1000-float(summary['offset_mV']))<1e-8,'Offset error')
        if (root/'forecast/predictions.npz').is_file():
            with np.load(root/'forecast/predictions.npz',allow_pickle=False) as z:
                trajectory=z[summary['sha256']]
                require(np.max(abs(trajectory-pred))<1e-8,'Controller error')
                print(regime,'maximum channel deviations',np.max(abs(trajectory-pred),axis=0).tolist())
        measured=y[900][2]-y[240][2]
        charge=1000*abs(pred[-1,2]-measured)
        errors=[abs(pred[t-240,0]-y[t][0]) for t in range(onset,901)]
        taper=(math.fsum(errors)-.5*(errors[0]+errors[-1]))/(900-onset)
        require(int(saved['observed_proxy_s'])==onset and abs(charge-float(saved['Q_abs_mAh']))<1e-7
                and abs(taper-float(saved['taper_MAE_A']))<1e-8,'Independent primary scores')
        print('Independent free replay',identifier,'onset_s',onset,'Q_abs_mAh',charge,'taper_MAE_A',taper)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--books',type=Path)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--review',action='store_true',help='Allow a summary package without NPZ and NPY for table checks')
    run(**vars(p.parse_args()))
