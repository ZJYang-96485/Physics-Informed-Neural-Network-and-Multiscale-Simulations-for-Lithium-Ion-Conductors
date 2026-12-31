"""Bounded raw-to-structured comparison. Pass local raw CSV and charge.parquet for an offline replay."""
from pathlib import Path
import argparse,csv,gzip,hashlib,io,json,math,os,sys
import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
STRUCT = HERE.parent/'kuhn'
RAW = '18650-LG-3500-MJ1-Cathode GITT_ch ohne EIS(2327).csv'
BYTES = 272569809
MD5 = '5dfc30192e168ac0fd15b4deb129f5ba'
HEAD = 'fd4a7072128567646ffe836808bf1504b337e09c8b6a0ea32427dd91dc1b5f9a'
FLOW = '243cde731cd7dbdd50ec8d0b2d10596a82987c005a28a220aeec135c5f2a4060'
SOURCE = '8692c4acc8cd7235ae3138f85622356866cddaa85bd352e9b10fc747444ad190'
N = 1375794
NAMES = ('timepoints [s]','currents [A]','voltages [V]','T [°C]','Command')
PICKS = (10,25,26,27,36)
# Header position including unnamed column 0.
FIELDS = (1,7,6,12,8,11,9,10,2,3,4)
CMD = {b'Charge':1,b'Pause':2,b'CalcOnce':3}
def need(ok,reason):
    if not ok:raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def readgz(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return list(csv.DictReader(f))

def table(rows):
    out=io.StringIO()
    w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()

def encode(x):
    if isinstance(x,np.generic):return x.item()
    raise TypeError(x)

def dump(obj):
    return (json.dumps(obj,sort_keys=True,indent=1,allow_nan=False,default=encode)+'\n').encode()

def emit(root,payload,cap):
    sys.path.insert(0,os.environ['P24_LIVE'])
    import manage
    need(root.parent in (manage.W24/'raw',manage.S/'raw'),'output root')
    need(sum(max(4096,(len(v)+4095)//4096*4096) for v in payload.values())<=cap,'output allocation')
    with manage.mutex():
        manage.check(int(os.environ['P24_PENDING']),os.environ['P24_FINISH']=='1')
        root.mkdir(exist_ok=True)
        for key,data in payload.items():
            p=root/key
            if p.exists():
                need(p.read_bytes()==data,'provenance collision '+key)
                continue
            tmp=p.with_suffix(p.suffix+'.part')
            with tmp.open('xb') as f:f.write(data)
            tmp.rename(p)

def ranges(parquet):
    with open(parquet,'rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()==SOURCE,'Parquet identity')
    f=pq.ParquetFile(parquet)
    edges=np.cumsum([0]+[f.metadata.row_group(j).num_rows for j in range(f.num_row_groups)],dtype='i8')
    need(len(edges)==77 and edges[-1]==N,'Parquet dimensions')
    return f,edges

def chosen(edges):
    keep=set()
    for name in ('excerpts','rest_fill'):
        for r in readgz(STRUCT/(name+'.csv.gz')):
            g,j=int(r['indices']),int(r['row_in_group'])
            if name=='excerpts' or j<30 or j%100==0 or any(abs(j-x)<=8 for x in (100,500,1500,3000,6000)):
                keep.add(int(edges[g]+j))
    return keep

class Source:
    def __init__(self,edges):
        self.kept=chosen(edges)
        self.edges=edges
        self.lines={}
        self.command=np.zeros(N,'u1')
        self.raw=np.full((N,len(FIELDS)),np.nan)
        self.header=None
        self.invalid=0
        self.first_bad=None
        self.ids=0
        self.repeats=0
        self.last=-1
        self.receipts=[]
    def accept(self,line,expected=None):
        try:
            cells=line.rstrip(b'\r\n').split(b',')
            if len(cells)!=18:raise ValueError('field count')
            j=int(cells[0])
            if not 0<=j<N:raise ValueError('id')
            if expected is not None and j!=expected:self.ids+=1
            if self.command[j]:
                self.repeats+=1
                return
            self.command[j]=CMD.get(cells[-1],255)
            self.raw[j]=[float(cells[i]) for i in FIELDS]
            if j in self.kept and self.command[j]!=255:
                # Public excerpt only after checking all non-command fields are numeric.
                if all(math.isfinite(float(x)) for x in cells[:-1]):
                    self.lines[j]=line
            self.last=j
        except (ValueError,OverflowError):
            if self.first_bad is None:self.first_bad=expected
            self.invalid+=1
    def ingest(self,stream,start,size,origin):
        received,count,tail=0,0,b''
        h=hashlib.sha256()
        md=hashlib.md5(usedforsecurity=False)
        first=None
        error=None
        try:
            while received<size:
                block=stream.read(min(256*1024,size-received))
                if not block:break
                received+=len(block)
                h.update(block)
                md.update(block)
                lines=(tail+block).splitlines(keepends=True)
                tail=b''
                if not lines[-1].endswith(b'\n'):tail=lines.pop()
                if received==len(block):
                    firstline=lines.pop(0)  # Range reads discard a possibly partial first line.
                    if start==0:
                        need(sha(firstline.rstrip(b'\r\n'))==HEAD,'header digest')
                        self.header=firstline
                if start+received==BYTES and tail:lines.append(tail)
                for line in lines:
                    if first is None:first=int(line.split(b',',1)[0])
                    self.accept(line,count if start==0 else None)
                    count+=1
                if received%(32*2**20)==0:print('streamed',received,'bytes',count,'rows',flush=True)
        except Exception as exc:
            error=type(exc).__name__
            print('stream error',error,flush=True)
        rec=dict(origin=origin,offset=start,size=received,sha256=h.hexdigest(),md5=md.hexdigest(),
                 n=count,first=first,last=self.last,error=error)
        self.receipts.append(rec)
        print(rec,flush=True)
        return rec

def fields(src,f,edges):
    maxima=np.zeros(4)
    different=np.zeros(4,dtype=int)
    within=np.zeros(4,dtype=int)
    badcommand=0
    first=None
    seen=0
    for g,(a,b) in enumerate(zip(edges[:-1],edges[1:])):
        good=src.command[a:b]>0
        if not good.any():continue
        z=f.read_row_group(g,columns=list(NAMES),use_threads=False)
        wanted=b'CalcOnce' if g in (0,2) else b'Charge' if g%2==0 else b'Pause'
        n=good.sum()
        seen+=n
        ref=[z[k].to_numpy(zero_copy_only=False)[good] for k in NAMES]
        badcommand+=int(np.count_nonzero(src.command[a:b][good]!=CMD[wanted]))
        need((ref[-1]==wanted.decode()).all(),'command partition')
        raw=src.raw[a:b][good,:4].copy()
        raw[:,0]*=3600.
        if wanted==b'Charge':raw[:,1]*=-1.
        err=np.abs(raw-np.array(ref[:4]).T)
        bad=(err>np.array([1e-7,1e-12,1e-12,1e-10])) | ~np.isfinite(err)
        if bad.any() and first is None:first=int(a+np.flatnonzero(good)[np.flatnonzero(bad.any(axis=1))[0]])
        maxima=np.maximum(maxima,np.nanmax(err,axis=0))
        different+=(err!=0).sum(axis=0)
        within+=bad.sum(axis=0)
    return dict(compared=int(seen),field_order=['time_s','current_A','potential_V','temperature_C'],
                max_abs=maxima.tolist(),unequal=different.tolist(),outside_tolerance=within.tolist(),
                first_outside=first,command_disagreement=badcommand)

def compare_values(actual,expected,where):
    if actual==expected:return
    if isinstance(actual,dict):
        need(actual.keys()==expected.keys(),where)
        for k,x in actual.items():compare_values(x,expected[k],where)
    elif isinstance(actual,list):
        need(len(actual)==len(expected),where)
        for a,b in zip(actual,expected):compare_values(a,b,where)
    else:need(math.isclose(float(actual),float(expected),abs_tol=1e-10,rel_tol=1e-10),where)

def scratch(src,f,edges,mode,nominal=None):
    stats=fields(src,f,edges)
    ok=src.command!=0
    stats["DataSet_minus_id_min_max"]=[float(fn(src.raw[ok,8]-np.flatnonzero(ok))) for fn in (np.min,np.max)]
    ds=np.diff(src.raw[:,8])
    changed=np.flatnonzero(np.isfinite(ds)&(ds!=1))
    gaps=[]
    for c in changed[:80]:
        gaps.append([int(c+1),int(np.searchsorted(edges,c+1,side="right")-1),float(ds[c]),float((src.raw[c+1,0]-src.raw[c,0])*3600)])
    stats["DataSet_nonunit_steps"]=len(changed)
    stats["DataSet_first_gaps_row_group_stride_s"]=gaps
    stats["DataSet_nonunit_steps_during_load"]=int(np.sum((src.command[changed]==1)&(src.command[changed+1]==1)))
    stats["nonfinite_by_col"]={str(ix):int(np.sum(~np.isfinite(src.raw[ok,k]))) for k,ix in enumerate(FIELDS)}
    for k,v in enumerate(("Ah_Ah","Wh_Wh","Ah_Step","Ah_Set"),4):
        d=np.diff(src.raw[:,k])
        d=d[np.isfinite(d)]
        stats[v]=dict(decreases=int(np.sum(d<0)),increases=int(np.sum(d>0)),changes_within_pause=int(np.sum((np.diff(src.raw[:,k])!=0)&(src.command[1:]==2)&(src.command[:-1]==2))))
    full=(len(src.receipts)==1 and src.receipts[0]['size']==BYTES and src.receipts[0]['md5']==MD5)
    print('fields',{k:v for k,v in stats.items() if not k.startswith('DataSet_first')},'invalid',src.invalid,'header',bool(src.header),'selected',len(src.lines),flush=True)
    if not src.lines or src.header is None:
        need(mode!='replay','excerpt missing')
        return
    # Retain counters on the pulse windows with flanking readings and the record endpoints.
    ix=np.concatenate([np.arange(edges[2*p+2]-1,edges[2*p+3]+1) for p in range(1,37)])
    ix=np.unique(np.r_[ix,0,N-1])
    ix=ix[src.command[ix]!=0]
    rows=src.raw[ix]
    temp=io.BytesIO()
    np.savez_compressed(temp,ids=ix,edges=edges,counters=rows[:,4:8])
    info=dict(member=RAW,record=15536952,version='1.0.0',license='CC BY 4.0',full_md5_verified=full,
              transfers=src.receipts,invalid=src.invalid,first_bad=src.first_bad,unexpected_index=src.ids,
              repeated_index=src.repeats,structured=stats,parquet=SOURCE,workflow=FLOW,
              requested_rows=len(src.kept),selected_rows=len(src.lines))
    selected=gzip.compress(src.header+b''.join(src.lines[k] for k in sorted(src.lines)),mtime=0)
    stats_file=dump(info)
    print('compressed excerpt',len(selected),'counter scratch',temp.tell(),flush=True)
    if mode=='replay':
        ref=json.loads((HERE/'tables'/'source.json').read_bytes())
        if full:
            need(stats['compared']==N and src.invalid==src.ids==src.repeats==0,'invalid CSV sequence')
            need(not any(stats['outside_tolerance']) and not stats['command_disagreement'],'full field disagreement')
        else:
            need(ref['structured']==stats and ref['selected_rows']==len(src.lines),'sparse summary disagreement')
        need(gzip.decompress(selected)==gzip.decompress((HERE/'tables'/'instrument.csv.gz').read_bytes()),
             'excerpt bytes')
        print('Full CSV verified' if full else 'Sparse CSV verified',stats['compared'],'mapped rows and retained bytes')
        if nominal is None:return
        from counters import calculate
        files=calculate(edges,ix,rows[:,4:8],f,nominal)
        for key,b in files.items():
            original=(HERE/'tables'/key).read_bytes()
            convert=json.loads if key.endswith('.json') else lambda bb:list(csv.DictReader(io.StringIO(bb.decode())))
            compare_values(convert(b),convert(original),key)
        print('Counter and weighting replay PASS')
        return
    dest=Path(os.environ['P24_LIVE'])/'work'/'raw'/mode
    emit(dest,{'source.json':stats_file,'instrument.csv.gz':selected,'counters.npz':temp.getvalue()},1860*1024)
    if full:need(stats['compared']==N and src.invalid==src.ids==src.repeats==0,'row verification')

def local_replay(file,parquet,nominal=None):
    """Verify all sparse offsets and prefix digests, then the *local* full original."""
    ref=json.loads((HERE/'tables'/'source.json').read_bytes())
    f,edges=ranges(parquet)
    need(file.stat().st_size==BYTES,'raw length')
    with file.open('rb') as raw:
        h=hashlib.sha256()
        for r in sorted(ref['prefixes'],key=lambda x:x['size']):
            while raw.tell()<r['size']:
                block=raw.read(min(262144,r['size']-raw.tell()))
                need(len(block),'missing prefix data')
                h.update(block)
            need(r['offset']==0 and h.hexdigest()==r['sha256'],'prefix identity')
        src=Source(edges)
        for r in ref['transfers']:
            start,size=r['offset'],r['size']
            need(0<=start<=start+size<=BYTES,'range bounds')
            raw.seek(start)
            if size:
                rec=src.ingest(raw,start,size,'local')
                need(all(rec[k]==r[k] for k in ('size','sha256','md5')),'range digest')
        scratch(src,f,edges,'replay',nominal)
        del src
        raw.seek(0)
        full=Source(edges)
        rec=full.ingest(raw,0,BYTES,'local')
        need(rec['size']==BYTES and rec['md5']==MD5,'deposit checksum')
        receipt=HERE/'full_digest.json'
        if receipt.is_file():
            expected=json.loads(receipt.read_bytes())
            need(rec['sha256']==expected['sha256'],'original CSV SHA-256')
        scratch(full,f,edges,'replay',nominal)
        print('Full SHA-256 from the supplied CSV',rec['sha256'])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('parquet',type=Path)
    ap.add_argument('--csv',type=Path,required=True)
    ap.add_argument('--nominal',type=Path,help='24O electrode/nominal.npz for all-pulse numerical replay')
    args=ap.parse_args()
    local_replay(args.csv,args.parquet,args.nominal)
