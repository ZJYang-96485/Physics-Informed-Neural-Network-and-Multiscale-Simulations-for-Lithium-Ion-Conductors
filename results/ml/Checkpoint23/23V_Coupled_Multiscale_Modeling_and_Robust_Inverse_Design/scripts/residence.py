"""Test the event detector and evaluate the sensitivity of exposure estimates."""
from trajectory import *
def check(b):
 # A deliberately known signal. No part of this unit test is pooled into physical results.
 H=b*np.array([4,4,2])[:,None]
 t=np.arange(1601)*.001
 pos=np.zeros((len(t),3,3));pos[:,0]=3*b[0];pos[:,2]=b[1]
 # Pass through a periodic face and come back. A brief aborted excursion should fail the dwell gate.
 trials=[]
 for flag in ['wrapped_return','short_visit','drift_only']:
    a=pos.copy()
    if flag!='drift_only':a[:,0]+=np.interp(t,[.30,.40,.41 if flag=='short_visit' else .95,.49 if flag=='short_visit' else 1.08],[0,1,1,0])[:,None]*b[0]
    drift=t[:,None]*np.array([.12,-.3,.14])
    x=(((a+drift[:,None])@np.linalg.inv(H))%1.)@H
    d,h=relative(x,H,np.array([3,27,8]))
    err=np.max(abs(d[:,0]-a[:,0]+a[0,0]))
    r,_,_=events(d+a[0,:1],.001,b,0,0)
    assert err<1e-8 and len(r)==(2 if flag=='wrapped_return' else 0)
    assert not r or (r[-1]['reversal'] and abs(r[0]['length_A']-2.815)<1e-7)
    trials.append(dict(test=flag,recovered=len(r),maximum_unwrap_error_A=err,source='detector unit test',passed=True))
 tab('Residence_Unit_Tests',trials)
def run():
 t=timer();b=read(F/'vacancy.npz')['cell_A']/np.array([2,2,1])[:,None]
 check(b)
 rows=[];cost=[];costset=[]
 for r in df('MD_Trajectory_Manifest').query("stage=='production'").itertuples():
    z=read(V/r.path);x=z['xyz_A'];Z=z['atomic_numbers']
    d,_=relative(x,z['cell_A'],Z)
    for rad in [.75,.9,1.05]:
        for dwell in [.075,.15,.3]:
            y,res,off=events(d+x[0,Z==3],r.dt_fs/1000,b,r.seed,r.T,dwell,rad)
            rows.append(dict(label=r.label,seed=r.seed,radius_A=rad,dwell_ps=dwell,committed=len(y),censored=sum(h['censored'] for h in res),unassigned=off,mean_uninterrupted_bound_ps=np.mean([h['residence_ps'] for h in res if h['censored']])))
    temp=z['T_K'];s=df('Static_Sensitivity').barrier_eV
    for source,E in [('CI_DFT',df('CI5').eV.max()),('CHGNet_samples',df('Potential_Validation').query("label=='CI5_3'").relative_eV.iloc[0]),('DFT_static_max',s.max()),('DFT_static_min',s.min())]:
        for nu in [1.e12,1.e13,1.e14]:
            # Use whole-replica mean kinetic temperature, not fluctuating instantaneous estimates.
            k=nu*np.exp(-E/(8.617333262e-5*temp.mean()))
            lam=6*.25*k*1.e-12
            cost.append(dict(seed=r.seed,target=r.T,mean_T=temp.mean(),source=source,E_eV=E,nu_per_s=nu,per_edge_s=k,ion_ps=r.ion_ps,expected=lam*r.ion_ps,ion_ps_for_30=30/lam,time_24Li_ns_for_30=30/lam/24000))
 tab('Residence_Sensitivity',rows);tab('Exposure_Scenarios',cost)
 q=pd.DataFrame(cost).groupby(['target','source','nu_per_s'],as_index=False)[['ion_ps','expected']].sum()
 q['p_at_least_one']=-np.expm1(-q.expected);q['multiple_for_mean_30']=30/q.expected
 tab('Sampling_Burden',q)
 done('Residence',t)
if __name__=='__main__':run()
