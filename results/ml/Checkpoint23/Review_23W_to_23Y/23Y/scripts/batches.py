from engine import *
import pandas as pd
def cases(tag):
 z=pd.read_csv(D/'loads.csv',keep_default_na=False,float_precision='round_trip')
 f={'bench':(z.block=='O01')|((z.block=='S01')&(z.design_template=='V9430')&(z.box_um<16)),
    'pilot':z.phase.eq('pilot'),'size':z.phase.eq('size_core'),'hold':z.phase.eq('reserved'),'option':z.phase.eq('size_optional')}
 return z[f[tag]]
def build(r,stage):
 isS=r.block.startswith('S');n=4*r.box_um if isS else 16
 scale=2 if stage in ['time','fine'] else 4 if stage in ['extra','super'] else 1
 dt=(.0025 if stage in ['time'] else .00125 if stage!='super' else .000625) if r.load=='bath' else 0
 return job(r.key,n*scale,dt,r.beta,r.internal_exchange,'fv' if isS else 'hyb',full=stage=='fine' and r.block in ('O01','S01') and r.rn_level=='reference' and (not isS or r.design_template=='V9430'))
def path(j):return A/(j['name']+'.json')
def row(j):
 a=read(path(j));assert a['status']=='complete',j['name']
 return dict(**j,cpu=a['cpu'],wall=a['wall'],peak_MB=a['peak_MB'],**a['result'])
def validate(tag):
 q=read(K/(tag+'_predictions.json'))
 assert all(sha(X/p)==h for p,h in q['inputs'].items())
def batch(tag,stage,w,lo=0,hi=40,part='all'):
 sel=cases(tag);sel=sel[sel.block.str[1:].astype(int).between(lo,hi)]
 if part=='S':sel=sel[sel.block.str.startswith('S')]
 if part=='O':sel=sel[sel.block.str.startswith('O')]
 if stage!='coarse':validate(tag)
 jobs=[build(r,level) for r in sel.itertuples() for level in (['time','fine'] if stage=='ref' else [stage]) if r.load=='bath' or level!='time']
 run(f'{tag}_{stage}_{lo}_{hi}_{part}',jobs,w)
if __name__=='__main__':
 batch(sys.argv[1],sys.argv[2],int(sys.argv[3]),*(list(map(int,sys.argv[4:6]))+sys.argv[6:]))
