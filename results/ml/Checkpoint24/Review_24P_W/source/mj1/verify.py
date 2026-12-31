"""Cross-check selected native MJ1 records against the compact 24P analysis clocks.
Default is read-only and standard library only. --books independently reconstructs
the selected raw fields in memory. --output can seal a new external directory.
"""
from pathlib import Path
from datetime import datetime
from decimal import Decimal as D
from collections import defaultdict
import argparse, csv, gzip, hashlib, json, re, sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]/'mj1'
DATA=BASE/'data'
SEALED=HERE/'tables'
CELLS=(2,3,6)
STEPS=(28,32,36)
COLUMNS=('I_A','V_V','Q_Ah','T1_C','E_Wh')

def require(test,msg):
    if not test:
        raise ValueError(msg)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def rows(path):
    with gzip.open(path,'rt',encoding='utf8',newline='') as f:
        yield from csv.DictReader(f)

def sec(clock):
    h,m,s=map(int,clock.split(':'))
    return 3600*h+60*m+s

def data(name):
    return rows(DATA/(name+'.csv.gz'))

def key(r):
    return int(r['cell']),int(r['step'])

def midpoint_runs(y):
    """Return first/last middle second and count for each qualifying parity run."""
    result=[]
    v=[D(y[j]['V_V']) for j in range(901)]
    for first in (1,2):
        run=[]
        for t in range(first,902,2):
            if t<900 and abs(v[t+1]-v[t-1])>D('1e-8') and abs(v[t-1]+v[t+1]-2*v[t])<D('2e-8'):
                run.append(t)
            else:
                if len(run)>=12:
                    result.append((run[0],run[-1],len(run)))
                run=[]
    return result

def selection():
    manifest=json.loads((DATA/'manifest.json').read_bytes())
    for k in ['books','steps','events','alerts','development','prefix','suffix']:
        name=k+'.csv.gz'
        require(digest(DATA/name)==manifest[name],name+' digest')
    y=defaultdict(dict)
    for k in ('development','prefix','suffix'):
        for row in data(k):
            c,s=key(row)
            if c in CELLS and s in STEPS:
                t=int(row['second'])
                require(t not in y[c,s],'Duplicated processed second')
                y[c,s][t]=row
    info={key(r):r for r in data('steps')}
    events={key(r):r for r in data('events')}
    alerts=defaultdict(list)
    for r in data('alerts'):
        alerts[key(r)].append(r)
    chosen={}
    runs={}
    for c in CELLS:
        for s in STEPS:
            block=y[c,s]
            require(sorted(block)==list(range(901)),'Processed clock')
            audit=info[c,s]
            first=int(audit['first_point'])
            require(int(audit['last_point'])==first+3600 and not audit['quarantine'],'Source coverage')
            event=events[c,s]
            tags=defaultdict(set)
            for label,t in [('start',0),('cutoff',240),('early',300),('late',580),('horizon',900),
                            ('stop',3600),('device',int(event['log_s'])),('proxy',int(event['onset_s'])),
                            ('drop',int(event['drop_s']))]:
                for j in range(max(0,t-10),min(3600,t+10)+1):
                    tags[j].add(label)
            for row in alerts[c,s]:
                t=int(float(row['t_s']))
                for j in range(t-10,min(3600,t+10)+1):
                    tags[j].add('alert')
            runs[c,s]=midpoint_runs(block)
            require(bool(runs[c,s])==('resampled' in audit['window_flags']),'Midpoint screen disagreement')
            for l,r,n in runs[c,s]:
                for j in range(l-4,r+5):
                    tags[j].add('midpoint_window')
                for j in range(l,r+1,2):
                    tags[j].add('midpoint')
            for j in list(range(-11,0))+list(range(3601,3612)):
                tags[j].add('rest')
            for j in sorted(tags):
                region='before' if j<0 else 'after' if j>3600 else 'charge'
                chosen[c,first+j]=(s,region,j,'|'.join(sorted(tags[j])))
    require({k for k,v in runs.items() if v}=={(2,32),(3,32)},'Changed flagged blocks')
    return chosen,y,runs,events,alerts

def native(books,selected):
    """Read the exact XML numeric strings and shared strings, independently choosing rows by ID."""
    sys.path.insert(0,str(BASE))
    from workbook import book,strings,xmlrows,labels
    pins={r['file']:r['sha256'] for r in data('books')}
    result={}
    get_point=re.compile(rb'<v>(\d+)</v>').search
    for c in CELLS:
        points={p for k,p in selected if k==c}
        with book(books,c,pins) as z:
            ss=strings(z)
            def picked(sheet,nskip):
                ret={}
                for i,raw in enumerate(xmlrows(z,sheet)):
                    if i<nskip:
                        continue
                    m=get_point(raw)
                    require(m is not None,'Unexpected source row')
                    p=int(m[1])
                    if p in points:
                        v=labels(raw,ss)
                        require(int(v[0])==p and p not in ret,'Duplicated point')
                        ret[p]=v
                require(set(ret)==points,'Missing requested ID')
                return ret
            primary=picked(5,1)
            aux=picked(9,2)
            for p in sorted(points):
                a,b=primary[p],aux[p]
                require(len(a)==10 and a[8]==b[1] and a[0]==b[0],'Temperature join')
                result[c,p]=dict(cell=str(c),DataPoint=a[0],step_type=a[1],step_clock=a[2],total_clock=a[3],
                                 date=a[8],I_A=a[4],V_V=a[5],Q_Ah=a[6],E_Wh=a[7],P_W=a[9],T1_C=b[2])
    return result

def derived(source,selected):
    starts={(c,s,j):source[c,p] for (c,p),(s,k,j,_) in selected.items() if j in (0,240)}
    out=[]
    for (c,p),(s,region,j,tags) in selected.items():
        row=source[c,p]
        active=region=='charge'
        rawq=D(row['Q_Ah'])
        role='development' if c in (2,3) else 'evaluation'
        use='outside'
        if active and j<=900:
            use='development' if c in (2,3) else 'prefix' if j<=240 else 'suffix'
        out.append(dict(**row,step=str(s if active else s+(-1 if region=='before' else 1)),
             charge_step=str(s),region=region,role=role,processed_s=str(j) if active else '',
             Q_from_start_Ah=str(rawq-D(starts[c,s,0]['Q_Ah'])) if active else '',
             Q_from_240_mAh=str(1000*(rawq-D(starts[c,s,240]['Q_Ah']))) if active else '',
             E_from_240_mWh=str(1000*(D(row['E_Wh'])-D(starts[c,s,240]['E_Wh']))) if active else '',
             processed_table=use,selection=tags))
    return out

def verify(books=None,output=None):
    selected,y,runs,events,alerts=selection()
    rebuilt=derived(native(books,selected),selected) if books is not None else None
    if output is not None:
        require(books is not None and not output.exists(),'Choose an unused output directory')
        from common import table,commit
        blob=table(rebuilt)
        require(len(blob)<130000,'Size cap')
        commit(output,{'matched.csv.gz':blob})
        folder=output
    else:
        folder=SEALED
    path=folder/'matched.csv.gz'
    require(digest(path)==json.loads((folder/'manifest.json').read_bytes())[path.name],'Table digest')
    payload=list(rows(path))
    if rebuilt is not None:
        require(payload==rebuilt,'Workbook reconstruction mismatch')
        print('Rebuilt every native and transformed field from 3 hash-verified XLSX files.')
    source={}
    for row in payload:
        c,p=int(row['cell']),int(row['DataPoint'])
        source[c,p]={k:row[k] for k in ['cell','DataPoint','step_type','step_clock','total_clock','date',*COLUMNS,'P_W']}
    require(set(source)==set(selected) and payload==derived(source,selected),'Native/processed join')
    overlap=rest=0
    indexed={}
    for (c,p),(s,region,j,tags) in selected.items():
        row=source[c,p]
        if region!='charge':
            require(row['step_type']=='Rest' and D(row['I_A'])==0,'Adjacent rest')
            rest+=1
            continue
        require(row['step_type']=='CCCV Chg' and sec(row['step_clock'])==j,'Step identity')
        indexed[c,s,j]=row
        if j<=900:
            require(all(D(row[k])==D(y[c,s][j][k]) for k in COLUMNS),'Processed field mismatch')
            overlap+=1
        if 'midpoint' in tags.split('|'):
            a,b=D(source[c,p-1]['V_V']),D(source[c,p+1]['V_V'])
            require(a!=b and abs(a+b-2*D(row['V_V']))<D('2e-8'),'Midpoint mismatch')
    for (c,s),spans in runs.items():
        for span in spans:
            print('Cell',c,'step',s,'alternating voltage midpoint run [first,last,count]',span)
        event=events[c,s]
        j=int(event['onset_s'])
        require(D(indexed[c,s,j-1]['V_V'])<D('4.1995')<=D(indexed[c,s,j]['V_V']),'Proxy bracket')
        require(indexed[c,s,int(event['log_s'])]['DataPoint']==event['log_DataPoint'],'Device marker')
        for alarm in alerts[c,s]:
            j=int(float(alarm['t_s']))
            x,z=indexed[c,s,j-1],indexed[c,s,j]
            require(z['DataPoint']==alarm['id'],'Alert point')
            dq=1000*(D(z['Q_Ah'])-D(x['Q_Ah']))-(D(x['I_A'])+D(z['I_A']))/D('7.2')
            de=1000*(D(z['E_Wh'])-D(x['E_Wh']))-(D(x['I_A'])*D(x['V_V'])+D(z['I_A'])*D(z['V_V']))/D('7.2')
            wall=(datetime.fromisoformat(z['date'])-datetime.fromisoformat(x['date'])).total_seconds()
            total=sec(z['total_clock'])-sec(x['total_clock'])
            require(abs(dq-D(alarm['Q_error_mAh']))<D('1e-8') and abs(de-D(alarm['E_error_mWh']))<D('1e-8')
                    and wall-1==float(alarm['wall_step_discrepancy_s'])
                    and total-1==float(alarm['total_step_discrepancy_s']),'Alert reconstruction')
            if c==6 and s==32:
                print('Cell 6 step 32 at',j,'s, delta Q mAh and E mWh',round(dq,8),round(de,8),'total clock interval',total)
    print('PASS. MJ1 rows',len(payload),'processed overlaps',overlap,'adjacent rest rows',rest,'9 high-rate blocks.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--books',type=Path)
    parser.add_argument('--output',type=Path)
    verify(**vars(parser.parse_args()))
