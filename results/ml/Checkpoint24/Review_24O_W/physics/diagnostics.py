"""Reanalyze only archived histories. No particle solves. All lag units mol/m^3."""
from features import *
import pandas as pd
sys.path.insert(0,str(HERE.parent/'electrode'))
from e24 import inputs
def rms(x):return np.sqrt(np.mean(x*x))
def main(parquet,out):
 out=Path(out);out.mkdir(exist_ok=True,parents=True)
 hist=pd.read_csv(N/'numerics/tables/refit.csv')
 old=[]
 for (k,a,shift),g0 in hist[hist.drive.isin(['flat','matched_end'])].groupby(['drive','arm','shift']):
  ref=g0.direct64; r=rms(ref);err=abs(g0.pred-ref);e=rms(err)
  dm=abs(ref-g0.direct48);dt=abs(g0.direct48-g0.half48);u=rms(dm)+rms(dt)+.01
  v=max(err+dm+dt+.01)
  old.append(dict(drive=k,arm=a,shift=shift,n=len(g0),R=r,e=e,u=u,ratio=(e+u)/(r-u),peak=v,wave_pass=int(r>11*u and (e+u)/(r-u)<.10 and v<631.04)))
 df=pd.DataFrame(old);print('legacy',len(df),df.wave_pass.sum(),df.ratio.max(),df.peak.max())
 df.to_csv(out/'prior_wave.csv',index=False)
 records=inputs(Path(parquet));clocks=[make_clock(r) for r in records];table=[]
 for arm in arms:
  mode=lag_response(clocks,setting('base'),arm=arm)
  def events(tag,law):return np.load(STORE/f'{tag}_{law}_{arm}.npz')['events'].reshape(36,10,7)
  arr=[events(*p)for p in [('base','robin'),('half','robin'),('placement','robin'),('mesh','robin'),('base','coupled'),('mesh','coupled')]]
  for j,(c,m) in enumerate(zip(clocks,mode)):
   kk=arr[0][j,:,1].astype(int);ind=np.searchsorted(c.selected,kk)
   assert np.array_equal(c.selected[ind],kk)
   cols=np.stack([b[j,:,4] for b in arr],1)
   for a,t,x,row in zip(['pre','reverse','onset','last','zero','2','10','30','60','120'],arr[0][j,:,2],m[ind]*C,cols,strict=True):
    table.append([arm,j+1,a,t,x,*row])
 q=pd.DataFrame(table,columns='arm pulse event relative_to_zero_s basis robin32 half32 shift32 robin48 coupled32 coupled48'.split())
 q.to_csv(out/'lag.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 res=[]
 for (arm,event),u in q.groupby(['arm','event']):
  res.append(dict(arm=arm,event=event,n=len(u),rms48=rms(u.robin48),err48=rms(u.basis-u.robin48),err32=rms(u.basis-u.robin32),mesh=rms(u.robin32-u.robin48),time=rms(u.robin32-u.half32),placement=rms(u.robin32-u.shift32),law=rms(u.robin48-u.coupled48)))
 pd.DataFrame(res).to_csv(out/'lag_errors.csv',index=False)
 print(pd.DataFrame(res).groupby('event').mean(numeric_only=True).round(4))
 print('Lag pooled rms / basis error / mesh / moving law')
 for event in ['last','2','120']:
  z=q[q.event==event];print(event,rms(z.robin48),rms(z.robin48-z.basis),rms(z.robin48-z.robin32),rms(z.robin48-z.coupled48))
 a=pd.read_csv(HERE/'paired/contrasts.csv')
 a=a[(a.units=='mV')&(a.law=='coupled')&(a.arm=='F-R_B')&(a['hist']=='A')&(a.observable.isin(['drop30','drop120']))]
 assert len(a)==2
 prev=pd.read_csv(N/'physical/results/refinement_mV.csv')
 assert len(prev)==144
 real=pd.read_csv(HERE/'physical.csv.gz')
 wide=real[real.tag.isin(['base','mesh','half'])].pivot(index=['arm','pulse'],columns=['law','tag'],values='D_mV')
 wide.columns=['_'.join(col)for col in wide.columns]
 both=prev.merge(wide.reset_index(),on=['arm','pulse'],validate='one_to_one')
 both['mean64_24N']=(both.lag64_d0+both.lag64_d1)/2
 both.to_csv(out/'bridge.csv',index=False)
 check=both[both.pulse>24]
 assert len(check)==48 and abs(check.mean64_24N.mean()-.611054266)<1e-8
 print(check[['mean64_24N','lag64_d0','lag48_d0','lag32','robin_base','robin_mesh','coupled_base']].mean())
 b=pd.read_csv(HERE.parent/'scoring/final/timing.csv');b=b[b.block=='all']
 v=pd.read_csv(HERE.parent/'scoring/final/rest.csv.gz');v=v[(v.pulse>=25)&v.t_s.isin([30,120])]
 trial=[]
 for _,z in a.iterrows():
  sec=int(z.observable[4:]);s=v[v.t_s==sec]
  assert len(s)==12
  lower=max(0.,abs(z.shift0)-z.endpoint_sum)*1000
  for t in [2,sec]:
   u=b[(b.s==t)&(b.method=='secant_1s')].iloc[0]
   # Four readings in contrast, half of remaining gap for timing alone.
   limit=lower/8
   trial.append(dict(end_s=sec,t_s=t,FR_B_uV=z.shift0*1000,allowance_uV=1000*z.endpoint_sum,remaining_uV=lower,
    peak_uV_s=u.peak_abs_uV_s,example5_ms=5000/u.peak_abs_uV_s,half_budget_each_uV=limit,timing_ms=1000*limit/u.peak_abs_uV_s,
    matched_coupled_vs_sphereA_median_abs_uV=np.median(abs(s.Y_coupled_mV-s.Y_sphereA_mV))*1000))
 print(pd.DataFrame(trial).round(4).to_string(index=False))
 pd.DataFrame(trial).to_csv(out/'design.csv',index=False)
if __name__=='__main__':main(*sys.argv[1:])
