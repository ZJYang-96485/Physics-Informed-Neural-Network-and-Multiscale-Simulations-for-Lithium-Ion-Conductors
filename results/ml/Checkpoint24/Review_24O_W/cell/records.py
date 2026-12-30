"""Pinned source and positive-charge step reader for Kim et al. v1 MJ1, DOI 10.17632/75dyz5mt6d.1.

Compact derived implementation of 24N's native step rules. Ignore excluded samples at
the markup gate before parsing numbers. Never persist workbooks or full source series.
"""
from pathlib import Path
import csv, hashlib, json, re, zipfile
import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE/'plan.json').read_text(encoding='utf8'))
DATA, PIN = PLAN['data'], PLAN['sha256']
REGIMES = DATA['regimes']
AMP = {int(s): a for s,a in DATA['program_A'].items()}
TRAIN, HELD = DATA['development'], DATA['exposed_evaluation']
STEPS = REGIMES['all']['test']
T0, T1 = 240, 900

def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def payload(a):
    return hashlib.sha256(np.ascontiguousarray(a,dtype='<f8').tobytes()).hexdigest()

def read_json(path, expected=None):
    if expected:
        require(digest(path)==expected, f'Integrity mismatch {path.name}')
    return json.loads(path.read_text(encoding='utf8'))

def write_json(path, obj):
    with path.open('x',encoding='utf8',newline='\n') as f:
        json.dump(obj,f,indent=1,allow_nan=False,default=lambda x:x.tolist())
        f.write('\n')

def save(path, rows):
    with path.open('x',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def rows(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def freeze(folder):
    write_json(folder/'manifest.json',{p.name:digest(p) for p in sorted(folder.iterdir()) if p.is_file()})

def check(folder):
    for name,h in read_json(folder/'manifest.json').items():
        require(name==Path(name).name and digest(folder/name)==h, f'Changed result {name}')

def chunks(z, sheet):
    """Bounded stream over the pinned, row-major XLSX XML."""
    name=f'xl/worksheets/sheet{sheet}.xml'
    with z.open(name) as f:
        tail=b''
        while block:=f.read(256*1024):
            records=(tail+block).split(b'</row>')
            tail=records.pop()
            for r in records:
                require(b'<row ' in r,'Unexpected row markup')
                yield r

def read_book(folder, hashes, c, limits):
    name=f'Cell{c}_Initial.xlsx'
    h=digest(folder/name)
    require(h==hashes[name], f'Wrong workbook {name}')
    groups={s:[] for s in limits}
    with zipfile.ZipFile(folder/name) as z:
        ss=[s.decode('utf8') for s in re.findall(rb'<t[^>]*>([^<]*)</t>',z.read('xl/sharedStrings.xml'))]
        def labels(row):
            return [ss[int(v)] if b't="s"' in m else v.decode()
                    for m,v in re.findall(rb'<c([^>]*)><v>([^<]*)</v>',row)]
        schedule=[labels(r) for r in chunks(z,2)]
        stages={int(r[0]):r for r in schedule if len(r)>1 and r[0].isdecimal()
                and r[1] in ('Rest','CCCV Chg','CC DChg')}
        require([i for i,r in stages.items() if r[1]=='CCCV Chg']==list(AMP),'Unexpected protocol')
        for s,command in AMP.items():
            v,a,cut=map(float,stages[s][3:6])
            require(abs(v-4.2)<1e-6 and abs(a-command)<1e-5 and
                    abs(cut-(.174 if s==4 else .175))<1e-5,'Unexpected command')
            if s in STEPS:
                require(stages[s-1][1:3]==['Rest','00:30:00.000'] and
                        stages[s-2][1]=='CC DChg' and list(map(float,stages[s-2][3:5]))==[1.75,2.5]
                        and stages[s][2]=='01:00:00.000','Unexpected prehistory or time limit')
        rec,aux=chunks(z,5),chunks(z,9)
        header=labels(next(rec))
        next(aux)
        head_t=labels(next(aux))
        require(header[:3]==['DataPoint','Step Type','Time'] and
                header[4:9]==['Current(A)','Voltage(V)','Capacity(Ah)','Energy(Wh)','Date']
                and head_t[:3]==['DataPoint','Date','T1'],'Unexpected column names')
        tag=str(ss.index('CCCV Chg')).encode()
        clock={}
        phase=0
        active=False
        values=re.compile(rb'<v>([^<]*)</v>').findall
        for rownum,row in enumerate(rec,1):
            auxrow=next(aux)
            # Only time and type for excluded observations.
            prefix=values(row,0,row.index(b'</c>',row.index(b'<c r="C'))+4)
            if prefix[1]!=tag:
                active=False
                continue
            if not active:
                phase+=4
                active=True
            if phase not in groups:
                continue
            tick=prefix[2]
            if tick not in clock:
                hh,mm,sec=ss[int(tick)].split(':')
                clock[tick]=3600*int(hh)+60*int(mm)+float(sec)
            t=clock[tick]
            if t>limits[phase]:
                continue
            val,temp=values(row),values(auxrow)
            require(int(val[0])==rownum and val[0]==temp[0] and val[8]==temp[1],'Row/date mismatch')
            groups[phase].append((t,float(val[4]),float(val[5]),float(val[6]),float(temp[2]),float(val[7])))
        require(next(aux,None) is None and phase==36,'Channel length or step count mismatch')
    audit=[]
    channels={}
    for s,raw in groups.items():
        y=np.array(raw,dtype=float)
        dt=np.diff(y[:,0])
        require(np.isfinite(y).all() and y[0,0]==0 and dt.min()>=0 and dt.max()<=2,'Bad step clock')
        y=y[np.r_[dt>0,True]]
        limit=limits[s]
        require(abs(np.median(y[1:50,1])-AMP[s])<.01 and np.min(np.diff(y[:,3]))>=-1e-8,'Current polarity or counter')
        if np.isfinite(limit):
            require(y[-1,0]==limit and y[240,0]==T0 and np.array_equal(y[:,0],np.arange(limit+1)),
                    'Expected complete native 1 s clock')
        channels[c,s]=y
        audit.append(dict(cell=c,step=s,program_A=AMP[s],limit_V=4.2,stop_A=.174 if s==4 else .175,
                   time_limit_s=3600 if s in STEPS else None,source_file=name,source_sha256=h,
                   used_s=y[-1,0],paired_rows=len(raw),duplicates=len(raw)-len(y),
                   max_gap_s=dt.max(),array_sha256=payload(y)))
    print('Matched native I/V/Q/T1/E',name,limits,flush=True)
    return channels,audit

def visible(folder, hashes):
    dev,pre,ledger,refs={},{},[],[]
    for c in TRAIN+HELD:
        limits=({4:np.inf,**{s:T1 for s in REGIMES['all']['train']}} if c in TRAIN else {s:T0 for s in STEPS})
        x,audit=read_book(folder,hashes,c,limits)
        ledger.extend(audit)
        if c in TRAIN:
            y=x.pop((c,4))
            q=y[:,3]-y[0,3]
            require(q[-1]>=3,'Short C/20 reference')
            distinct=np.r_[np.diff(q)>0,True]
            refs.append(np.interp(np.arange(3001)*.001,q[distinct],y[distinct,2]))
            dev.update(x)
        else:
            pre.update(x)
    return dev,pre,np.median(refs,axis=0),ledger
