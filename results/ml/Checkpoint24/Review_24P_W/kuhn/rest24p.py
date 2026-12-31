"""Complete the native 0–120 second windows for five predeclared pulses.
Only rows not already retained in the paired excerpts are included.
"""
from common24p import *
import pyarrow.parquet as pq
def bridge(file):
    check_stage('audit')
    old=set()
    with gzip.open(HERE/'excerpts.csv.gz','rt')as f:
        for row in csv.DictReader(f):
            if row['phase']=='pause':old.add((int(row['indices']),int(row['row_in_group'])))
    f=pq.ParquetFile(file)
    added=[];counts={}
    for p in PICKS:
        g=2*p+3
        data=f.read_row_group(g,columns=list(FIELDS[1:5]),use_threads=False)
        t,a,v,T=tuple(data[k].to_numpy(zero_copy_only=False) for k in FIELDS[1:5])
        end=np.searchsorted(t-t[0],120.)
        require(end<len(t) and np.all(a==0.),'unsupported rest')
        source_indices=[i for i in range(end+1) if (g,i) not in old]
        for i in source_indices:
            added.append(dict(pulse=p,indices=g,row_in_group=i,native_s=t[i],instrument_A=a[i],
                              potential_V=v[i],T_degC=T[i]))
        counts[p]=dict(last_index=int(end),additional=len(source_indices))
    payload={'rest_fill.csv.gz':table(added,'.17g')}
    print('Retained omitted rows',len(added),len(payload['rest_fill.csv.gz']))
    return payload,dict(rows=len(added),counts=counts)
if __name__=='__main__':
    f=Path(sys.argv[1])
    require(sha(f)==NATIVE,'unexpected member')
    data,stats=bridge(f)
    if len(sys.argv)>2:emit('rest',data,stats)
