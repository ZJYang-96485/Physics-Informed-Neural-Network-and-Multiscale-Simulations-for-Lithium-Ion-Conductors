"""Retain solver receipts for each scored arm and two presentation traces.
Run with python -B retention.py [path/to/Review_24Q_W]. No file mutation.
"""
import csv
import gzip
import io
import json
import sys
from itertools import product
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PAIR = ('48_BF_A_64_0_1_base','48_SF_A_64_0_1_base')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(rows):
    f = io.StringIO()
    w = csv.writer(f,lineterminator='\n')
    for row in rows:
        w.writerow([format(v,'.12g') if isinstance(v,float) else v for v in row])
    return f.getvalue()


def extract(q):
    with gzip.open(q/'simulation/cases.json.gz','rt',encoding='utf8') as f:
        source = json.load(f)
    ledger = [['case','source','parent','site_seed','random_axis_seed_if_R','mask','texture',
               'history','mesh','placement_index','dt_s','steps','rejected','status',
               'area_um2','loaded_rise_uV','loaded_lag_mol_m3','loaded_peak_A_m2',
               'loaded_particle_A','delta_filling','min_X','max_X','inventory_error','integral_error']]
    trace = [['case','time_s','state','layer_mA','rise_mV','particle_pA','slot_pA',
              'lag_mol_m3','positive_pA']]
    for p,m,o,h,(n,d) in product([48,*range(240415,240422)],'BS','FR','AB',[(32,0),(64,0),(64,1)]):
        name = f'{p}_{m}{o}_{h}_{n}_{d}_1_base'
        r = source[name]
        a = r['audit']
        e = r['events'][2]
        require(r['id']==name and e['event']==240 and e['I_A']==.0005,name)
        require(a['steps']==720 and a['rejected']==0 and 0<=a['low']<=a['high']<=1,name)
        require(max(abs(a[k]) for k in ['inventory','integral'])<1e-6,name)
        ledger.append([name,r['source'],p,24160000+p,24170000+p if o=='R' else '',m,o,h,n,d,
                       .5,a['steps'],a['rejected'],'complete',r['area'],(e['mV']-4000)*1000,
                       e['lag'],e['max_j'],e['particle_A'],e['qfrac'],a['low'],a['high'],
                       a['inventory'],a['integral']])
    with np.load(q/'simulation/planes.npz',allow_pickle=False) as archive:
        for name in PAIR:
            rows = archive[name+'_trace']
            require(rows.shape==(75,7) and np.isfinite(rows).all(),name)
            np.testing.assert_array_equal(rows[:,0],np.sort(np.r_[np.arange(0,361,5),240,242]))
            for t,i,v,net,slot,lag,pos in rows.tolist():
                state = 'initial' if t==0 else ('loaded' if i else 'rest')
                if t==240 and i:
                    event = source[name]['events'][2]
                    require(abs(v-event['mV'])<1e-6 and abs(lag-event['lag'])<1e-4,name)
                trace.append([name,t,state,i*1e3,v-4000,net*1e12,slot*1e12,lag,pos*1e12])
    require(len(ledger)==193 and len(trace)==151,'Retention counts')
    return {'cases.csv':encode(ledger),'two_traces.csv':encode(trace)}


if __name__=='__main__':
    q = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'Review_24Q_W'
    for name,body in extract(q).items():
        require(body==(ROOT/'data'/name).read_text(encoding='utf8'),name)
    print('PASS. 192 simulation receipts and two traces of 75 samples each.')
