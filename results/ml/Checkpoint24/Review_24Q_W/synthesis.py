"""Check main textual decisions from the released tables. Does not run new simulations."""
import io,csv,gzip,sys
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'detection'))
from scorer import wilson
def load(name):
    f=ROOT/(name+'.csv.gz')
    return list(csv.DictReader(io.StringIO(gzip.decompress(f.read_bytes()).decode() if f.is_file()else f.with_suffix('').read_text('utf8'))))
def extent(rows,key):
    vals=[float(r[key])for r in rows]
    return min(vals),max(vals)
def signals():
    tab=load('detection/signals');rows=defaultdict(list)
    for r in tab:
        calls,abstain,bad,n=map(int,[r[k]for k in ['call','abstain','opposite','n']])
        lo,hi=wilson(calls,n)
        assert n==4096 and calls+abstain+bad==n
        assert abs(float(r['low'])-lo)<1.e-9 and abs(float(r['high'])-hi)<1.e-9
        assert int(r['gate'])==int(lo>=.8 and float(r['worst_null_upper'])<=.05)
        rows[r['scenario'],r['design'],r['parent'],r['history'],r['reverse']].append(r)
    out=[]
    for (c,d,p,h,v),rr in sorted(rows.items()):
        assert {r['placement']for r in rr}=={'0','1'}and len(rr)==2
        dct=dict(scenario=c,design=d,parent=p,history=h,reverse=v,both_pass=min(int(r['gate'])for r in rr),
            correct_lower_worst=extent(rr,'low')[0],null_upper_worst=extent(rr,'worst_null_upper')[1])
        for r in rr:
            for name in ['opposite','abstain']:
                a,b=wilson(int(r[name]),4096)
                dct[name+'_p'+r['placement']+'_lo']=a
                dct[name+'_p'+r['placement']+'_hi']=b
        out.append(dct)
    assert len(out)==1248
    for code in ('read5','hidden','moving','specimen','q191','combined','combined_moving'):
        for d in ['fixed','balanced','balanced_ref']:
            q=[x for x in out if x['scenario']==code and x['design']==d and x['reverse']=='0']
            assert len(q)==16
            print(code,d,'pass',sum(x['both_pass']for x in q),'worst false call UCL',round(extent(q,'null_upper_worst')[1],4))
            if d=='balanced'and code in ('read5','hidden','q191','combined','moving','specimen'):
                assert sum(x['both_pass']for x in q)==(16 if code in ('read5','hidden')else 0)
    return out
def main():
    if not __debug__:raise SystemExit('Do not use -O')
    x=load('simulation/margins');arms=load('simulation/arms');loc=load('simulation/locations')
    assert len(arms)==1515 and sum(int(q['rejected'])for q in arms)==0
    assert sum(r['source']=='new'for r in arms)==1327
    for m,counts in zip('OSPN',[(16,0,0),(15,0,1),(12,3,1),(12,0,4)]):
        q=[r for r in x if r['mask']==m]
        assert tuple(sum(r['decision']==k for r in q)for k in ['shrinks','grows','unresolved'])==counts
        if m=='S':
            assert sum(int(r['parent'])>=240418 and r['decision']=='shrinks' for r in q)==8
            assert sum(r['sign']=='0'for r in q)==6
    for mask in ('S-B','P-B','N-B'):
        q=[r for r in loc if r['second_minus_first']==mask and r['texture']in ('F','R')]
        assert len(q)==32 and all(r['sign']=='-1'for r in q)
        print(mask,'signed shifts, uV',extent(q,'p0_uV'),extent(q,'p1_uV'))
    sh=[r for r in loc if r['second_minus_first']=='L-H' and r['texture']=='F-R']
    assert Counter(r['sign']for r in sh)=={'-1':2,'1':6}
    for mask,exp in [('S',31.66),('P',-30.64)]:
        r=next(k for k in x if k['parent']=='240419'and k['mask']==mask and k['history']=='B')
        assert abs(float(r['S0'])-exp)<.005
    half=load('ebsd/half_effects')
    z=[r for r in half if r['contrast']=='ordered'and r['history']=='A']
    assert {r['window']:round(float(r['fine_delta_uV']))for r in z}=={'original':-886,'balanced':162}
    result=signals()
    if len(sys.argv)>1:
        target=Path(sys.argv[1]);assert not target.exists()
        buf=io.StringIO();write=csv.DictWriter(buf,list(result[0]),lineterminator='\n')
        write.writeheader();write.writerows(result)
        target.write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
    else:
        saved=load('detection/paired')
        for a,b in zip(result,saved,strict=True):
            for k,v in a.items():
                if isinstance(v,float):assert abs(float(b[k])-v)<1.e-9
                else:assert str(v)==b[k]
    print('Main sign, count and observation decisions passed.')
if __name__=='__main__':main()
