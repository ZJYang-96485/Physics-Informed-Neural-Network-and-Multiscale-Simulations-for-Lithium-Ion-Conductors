"""Same +x normal and wet area. Move the wet region between lower and upper y."""
from sources import HERE,save,require,fhash
from texture import reconstruct
from pulse import cell_data,response,bath,flux_check,bridge,B,X,F,C,va,diags
from campaign import guard,table_entry,csvbytes,pack
import numpy as np
from itertools import product
import json,io,argparse
from pathlib import Path

# (ratio, finite contact resistance, texture)
MODELS={
    'ordered':(8.,True,'ordered'), 'permuted':(8.,True,'permuted'),
    'iso':(1.,True,'ordered'), 'homogeneous':(1.,False,'ordered'),
    'no_contact':(8.,False,'ordered'),'pixel':(8.,True,'native')
}
GRID={'base':(1,.5),'half_step':(1,.25),'fine':(2,.5)}
WINDOWS=['original','balanced']
MASK=['lower','upper']

def half_run(p,mask,history,model,level,dt):
    ratio,gb,texture=MODELS[model]
    mode,stack,nz,D0,port,trace='full','column',2,4e-15,'right',False
    L=len(p['grain'])*50e-9
    beta=.06*bridge.L/L if gb else 0.
    d=cell_data(p,texture,level,nz,beta,mode,ratio,stack)
    K,h,nc,f=d['K'],d['h'],d['nc'],d[port]
    ny,nz=d['shape'][1:]
    require(ny%2==0 and len(f)==ny*nz,'two equal halves')
    wet=np.repeat(np.arange(ny)<ny//2,nz)
    if mask=='upper': wet=~wet
    surface_grain=d['volume_grain'][-1].ravel()[wet]
    f=f[wet]
    require(len(f)*2==len(d[port]),'half area')
    N=K.shape[0]
    mass=h**3*L**2/(D0*dt)
    fac=h*h*L/(F*C*D0)
    A=K+diags(np.r_[np.full(nc,mass),np.zeros(N-nc)])
    lu,R,Z=response(A,f,fac)
    area=len(f)*(h*L)**2
    volume=nc*(h*L)**3
    u=np.zeros(N)
    charge=0.
    steps=[(90,.001),(90,.00025)]
    if history=='B': steps.reverse()
    checks=np.zeros(7)
    low=high=X
    events=[]
    fields={}
    t=0.
    for duration,current in steps+[(60,.0005),(0,0.),(120,0.)]:
        frozen=duration==0
        target=current*volume/(area*va)
        for _ in range(max(1,round(duration/dt))):
            old=u
            if frozen:
                # Massless boundary solves alone. Reuse the exact loaded bulk.
                flu,FR,FZ=response(K[nc:,nc:],f-nc,fac)
                base=flu.solve(-(K[nc:,:nc]@old[:nc]))
                uf,j,v,it=bath(base,f-nc,FR,FZ,target)
                u=np.r_[old[:nc],uf]
                require(np.array_equal(old[:nc],u[:nc]),'interruption')
                defect=(K@u)[nc:]
                defect[f-nc]+=fac*j
            else:
                t+=dt
                charge+=dt*current
                rhs=np.zeros(N)
                rhs[:nc]=mass*old[:nc]
                u,j,v,it=bath(lu.solve(rhs),f,R,Z,target)
                defect=A@u-rhs
                defect[f]+=fac*j
            avg=X-charge/(va*F*C)
            low=min(low,X+u.min())
            high=max(high,X+u.max())
            xs=X+u[f]
            inverse=B*np.arcsinh(j/(4*np.sqrt(xs*(1-xs))))-u[f]
            full_j=np.zeros(ny*nz)
            full_j[wet]=j
            err,J=flux_check(d,u,old,0 if frozen else mass,full_j,port,fac)
            checks=np.maximum(checks,[abs(X+u[:nc].mean()-avg),abs(j.mean()-target),
                abs(inverse-v).max(),abs(defect).max(),err,it,abs(1e6*(j.sum()*(L*h)**2*va/volume-current))])
            if t in (90,180,240,242,250,360):
                J=J*(C*D0/L*1e6)
                ev='zero' if frozen else str(int(t))
                bulk=X+u[:nc]
                uniform=B*np.arcsinh(target/(4*np.sqrt(avg*(1-avg))))+X-avg
                events.append(dict(event=ev,deltaV_uV=v*1e6,above_uniform_uV=(v-uniform)*1e6,
                    mean_occupancy=bulk.mean(),Jx_umol_m2s=J[:,0].mean(),
                    Jy_rms_umol_m2s=np.sqrt(np.mean(J[:,1]**2)),Jz_rms_umol_m2s=np.sqrt(np.mean(J[:,2]**2)),
                    Jy_mean=J[:,1].mean(),Jz_mean=J[:,2].mean(),lag_mol_m3=(bulk.mean()-xs.mean())*C,
                    I_mA=current*1e3,patch_pos_fA=j.clip(min=0).mean()*area*1e15,
                    patch_neg_fA=j.clip(max=0).mean()*area*1e15,
                    patch_net_fA=j.mean()*area*1e15,remaining_mol=bulk.mean()*volume*C,
                    min_X=bulk.min(),max_X=bulk.max(),surface_min_X=xs.min(),surface_max_X=xs.max()))
                if ev in ('240','zero','242','360'):
                    fields[ev]=np.c_[bulk,J].reshape(*d['shape'],4)
                    fields[ev+'_j']=full_j.reshape(d['shape'][1:])
    require(max(checks[:5])<1e-10 and checks[-1]<1e-8 and low>0 and high<1,'pulse residuals')
    fraction=np.mean(surface_grain==0)
    require(area>0 and volume>0 and abs(area-.5*L*.1e-6)<1e-27,'area')
    audit=dict(L_um=L*1e6,beta=beta,dt=dt,level=level,ratio=ratio,
        area_um2=area*1e12,volume_um3=volume*1e18,min_X=low,max_X=high,
        first_id=int(p['labels'][0]),second_id=int(p['labels'][1]),
        first_share=fraction,second_share=1-fraction,
        **dict(zip(['inventory_abs','rate_abs_A_m2','kinetic_abs_V','linear_abs',
                    'face_abs','max_updates','source_abs_uA'],checks)))
    return audit,events,fields

def reduce(arms):
    rows=[]
    for window,h in product(WINDOWS,'AB'):
        sub=[r for r in arms if r['window']==window and r['history']==h]
        v={(r['model'],r['mask'],r['setting']):r['load_uV'] for r in sub}
        require(len({r['area_um2'] for r in sub})==1 and len({r['volume_um3'] for r in sub})==1,'fixed geometry')
        terms=[(m,{m:1}) for m in MODELS if window=='balanced' or m!='permuted']
        terms.extend([('tensor_at_contact',{'ordered':1,'iso':-1}),
            ('contact_tensor_interaction',{'ordered':1,'iso':-1,'no_contact':-1,'homogeneous':1})])
        if window=='balanced': terms.append(('assignment',{'ordered':1,'permuted':-1}))
        for name,weights in terms:
            change=lambda side,k:sum(w*v[m,side,k] for m,w in weights.items())
            delta=lambda k:change('upper',k)-change('lower',k)
            allowance=sum(abs(w)*(abs(v[m,side,'base']-v[m,side,'fine'])+
                 abs(v[m,side,'base']-v[m,side,'half_step'])+.001)
                 for m,w in weights.items() for side in MASK)
            stable=lambda fn:len({np.sign(fn(k)) for k in GRID})==1 and abs(fn('fine'))>allowance
            reduction=lambda k:abs(change('lower',k))-abs(change('upper',k))
            if name=='homogeneous':
                require(max(abs(delta(k)) for k in GRID)<1e-6,'homogeneous mirror')
            rows.append(dict(window=window,history=h,contrast=name,lower_fine_uV=change('lower','fine'),
                upper_fine_uV=change('upper','fine'),base_delta_uV=delta('base'),half_step_delta_uV=delta('half_step'),
                fine_delta_uV=delta('fine'),allowance_uV=allowance,qualified_delta=int(np.sign(delta('fine'))) if stable(delta) else 0,
                assignment_reduction_uV=reduction('fine') if name=='assignment' else '',
                qualified_reduction=int(np.sign(reduction('fine'))) if name=='assignment' and stable(reduction) else 0))
    return rows

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--paired',action='store_true',help='Balanced A ordered and permuted, all numerical settings')
    args=ap.parse_args()
    if not args.paired and args.out is None:ap.error('--out needed for full replay')
    guard()
    plan=json.loads((HERE/'halves.json').read_bytes())
    for k,v in plan['hashes'].items():require(fhash(HERE/k)==v,k)
    patches,_=reconstruct()
    arms=[]
    events=[]
    images={}
    for w,h,model in product(WINDOWS,'AB',MODELS):
        if w=='original' and model=='permuted':continue
        if args.paired and (w!='balanced' or h!='A' or model not in ('ordered','permuted')): continue
        print(w,h,model,flush=True)
        for mask,s in product(MASK,GRID):
            audit,ev,fields=half_run(patches[w],mask,h,model,*GRID[s])
            tag=dict(window=w,history=h,model=model,mask=mask,setting=s)
            arms.append(dict(**tag,**table_entry(audit,ev)))
            for e in ev:
                events.append(dict(**tag,**{k:e[k] for k in ('event','deltaV_uV','mean_occupancy','lag_mol_m3',
                    'patch_pos_fA','patch_neg_fA','patch_net_fA','Jx_umol_m2s','Jy_mean','Jz_mean','I_mA')}))
            if s=='base' and model=='ordered' and h=='A':
                images[w+'_'+mask]=fields['240'][:,:,0,:]
                images[w+'_'+mask+'_j']=fields['240_j']
    if args.paired:
        from verify import compare,rows
        ref=[r for r in rows('half_arms.csv.gz') if r['window']=='balanced' and r['history']=='A' and r['model'] in ('ordered','permuted')]
        compare(ref,arms)
        require(len(arms)==12,'paired')
        print('PASS balanced A same-face half masks, 12 matched cases')
        return
    require(len(arms)==132,'full')
    reduced=reduce(arms)
    save(args.out/'half_arms.csv.gz',pack(arms))
    save(args.out/'half_events.csv.gz',pack(events))
    save(args.out/'half_effects.csv',csvbytes(reduced))
    b=io.BytesIO()
    np.savez_compressed(b,**images)
    save(args.out/'half_views.npz',b.getvalue())
    print('PASS 132 same-face cases')
if __name__=='__main__': main()

