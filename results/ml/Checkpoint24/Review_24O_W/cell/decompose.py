"""Post-score accounting only. No refit and no intervention in forecasts.

Contrast terminal law evaluated at observed states with the frozen free prediction.
Keep the ambiguity due to the I by charge cross term by evaluating both orders.
"""
from pathlib import Path
import argparse
import numpy as np
from records import (HERE, PIN, HELD, T0, T1, read_book, read_json, write_json, rows,
                     save, freeze, check, digest, payload, require)
from predict import admit

def decomposition(y,p,fit,bias,mode,u,obs,pred,c,regime):
    i,v,q,temp,_=y[T0:,1:].T
    ip,vp,charge,tp,_=p.T
    q=q-y[0,3]
    qp=charge+q[0]
    b0,bq,rl,rh,ba,bt,g=fit['fits']['be37']['beta']
    tau=np.asarray(mode['tau'])
    weight=np.asarray(mode['weights'][0])
    def memory(current):
        state=np.zeros_like(tau)
        z=[0.]
        for a,b in zip(current[:-1],current[1:]):
            state=(state*tau+.5*(a+b))/(tau+1.)
            z.append(float(state@weight))
        return np.array(z[T0:])
    z=memory(y[:,1])
    zp=memory(np.r_[y[:T0,1],ip])
    def equilibrium(x):
        return np.interp(x*1000,np.arange(3001),u)+b0+bq*x/3.
    def R(x):
        return rl+(rh-rl)*x/3.
    def kin(x):
        return ba*np.arcsinh(x/3.5)
    on_measured=equilibrium(q)+R(q)*i+kin(i)+bt*(temp-25)+bias+g*z
    err=vp-v
    idx=max(obs,pred)-T0
    require(0<idx<len(i)-1,'Need a shared taper')
    dt=T1-max(obs,pred)
    def window(x):
        return np.trapezoid(x[idx:])/3.6
    voltages=[]
    currents=[]
    summary=dict(regime=regime,cell=c,observed_s=obs,predicted_s=pred,shared_s=dt,
                 residual_at_observed_onset_mV=1000*(on_measured[obs-T0]-v[obs-T0]))
    for order in ['I_first','Q_first']:
        resistance=R(q) if order=='I_first' else R(qp)
        loading=ip if order=='I_first' else i
        dv_i=resistance*(ip-i)+kin(ip)-kin(i)
        dv_q=equilibrium(qp)-equilibrium(q)+loading*(R(qp)-R(q))
        dv_t=bt*(tp-temp)
        dv_z=g*(zp-z)
        law=on_measured-v
        maxerr=np.max(np.abs((law+dv_q+dv_t+dv_z+dv_i-err)[1:]))
        require(maxerr<1e-9,'Voltage accounting mismatch')
        dvdi=np.divide(kin(ip)-kin(i),ip-i,out=ba/np.sqrt(i*i+3.5**2),where=np.abs(ip-i)>1e-9)+resistance
        require(np.min(dvdi)>0,'Nonmonotone effective slope')
        attrib=dict(closure=-law/dvdi,charge=-dv_q/dvdi,temperature=-dv_t/dvdi,
                    memory=-dv_z/dvdi,terminal=err/dvdi)
        residual=ip-i-sum(attrib.values())
        require(max(abs(residual[idx:]))<1e-8,'Current accounting mismatch')
        voltages.append(dict(**summary,order=order,
                 closure900_mV=1000*law[-1],current900_mV=1000*dv_i[-1],charge900_mV=1000*dv_q[-1],
                 temperature900_mV=1000*dv_t[-1],memory900_mV=1000*dv_z[-1],
                 terminal_error900_mV=1000*err[-1],effective_slope900_mohm=1000*dvdi[-1],max_residual_V=maxerr))
        currents.append(dict(**summary,order=order,**{k+'900_A':x[-1] for k,x in attrib.items()},
                 error900_A=ip[-1]-i[-1],**{k+'_mAh':window(x) for k,x in attrib.items()},
                 shared_error_mAh=window(ip-i),max_residual_A=max(abs(residual[idx:]))))
    return voltages,currents

def run(books,kit,root,out,guard=False):
    require(not out.exists(),'Fresh path required')
    f=root/'forecast'
    check(f)
    check(root/'scores')
    kitdata=read_json(kit/'reference/events.json',PIN['kit_events_with_workbook_hashes'])
    ctrl={r['id']:r for r in rows(f/'controller.csv')}
    saved={r['id']:r for r in rows(root/'scores/per_case.csv')}
    labels={int(r['cell']):r for r in rows(root/'scores/native.csv') if r['step']=='36'}
    info=read_json(f/'fits.json')
    mode=read_json(f/'basis.json')['be37']
    ref=np.load(f/'reference.npy',allow_pickle=False)
    volts,amps=[],[]
    with np.load(f/'predictions.npz',allow_pickle=False) as z:
        for c in HELD:
            data,_=read_book(books,kitdata['native_sha256'],c,{36:T1})
            y=data[c,36]
            require(payload(y)==labels[c]['table_sha256'],'Outcome changed')
            for regime in ['all','lower']:
                name=f'{regime}_c{c}s36_be37_main'
                b=ctrl[name]
                r=saved[name]
                p=z[b['sha256']]
                v,a=decomposition(y,p,info[regime],float(b['offset_mV'])*.001,mode,ref,
                                    int(r['observed_proxy_s']),int(r['predicted_proxy_s']),c,regime)
                require(abs(a[0]['shared_error_mAh']-float(r['signed_decay_mAh']))<1e-8,'Original split mismatch')
                volts.extend(v)
                amps.extend(a)
    summary=[]
    for order in ['I_first','Q_first']:
        for regime in ['all','lower']:
            row=dict(regime=regime,order=order,cells=4)
            for group in [volts,amps]:
                which=[r for r in group if r['order']==order and r['regime']==regime]
                for k in which[0]:
                    if k not in ['cell','regime','order'] and not k.startswith('max_residual'):
                        row[k]=np.mean([r[k] for r in which])
            summary.append(row)
    admit(guard)
    out.mkdir(parents=True)
    for name,table in [('voltage',volts),('current',amps),('summary',summary)]:
        save(out/(name+'.csv'),table)
    write_json(out/'receipt.json',dict(label='post-score algebraic diagnostic only',cases=8,orders=2,
          scorer=digest(Path(__file__)),forecast=digest(f/'manifest.json'),scores=digest(root/'scores/manifest.json')))
    freeze(out)
    print('Post-score terminal and shared-taper balance passed, 8 frozen 3C forecasts and two orderings.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ['books','kit','out']:
        p.add_argument('--'+field,type=Path,required=True)
    p.add_argument('--root',type=Path,default=HERE)
    p.add_argument('--guard',action='store_true')
    run(**vars(p.parse_args()))
