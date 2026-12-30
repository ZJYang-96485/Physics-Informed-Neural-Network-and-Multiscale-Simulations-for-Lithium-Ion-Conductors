"""Isolated copy tests. No future potential must reach any fitted transformation."""
import numpy as np
from e24 import TIME, CURRENT, TEMP, VOLT, cols, inputs, rc_all, require, hash_payload
from eforecast import average_features, forecasts

def verify(parquet,records,states,physical,fit):
    rows=[]
    for j,(x,z) in enumerate(zip(records,states,strict=True)):
        raw={k:a[j] for k,a in physical.items()}
        baseline=forecasts(x,z,average_features(x,raw),fit)
        p=j+1
        g=2+2*p
        cut=len(x['t'])//2
        def isolated(mode):
            seen=[]
            def reader(f,group,names):
                # Delete every suffix potential and temperature at the reader boundary.
                if VOLT in names or TEMP in names:
                    require(group<g,'request for deleted suffix channel')
                    if VOLT in names:seen.append(group)
                data=cols(f,group,names)
                if mode=='current' and group==g and CURRENT in names:
                    t,i,c=data
                    i=i.copy()
                    i[cut+1:]*=1.137
                    data=t,i,c
                if mode=='duration' and group==g+1:
                    # Compress the copy's late Pause to 361 s, retaining row count and early times.
                    t,i,c=data; elapsed=t-t[0]
                    later=t[0]+120.+(elapsed-120.)*(361.-120.)/(elapsed[-1]-120.)
                    data=np.where(elapsed>120.,later,t),i,c
                return data
            sample=inputs(parquet,True,stop=p,reader=reader)
            require(seen==list(range(3,g,2)),'unexpected predictor voltage groups')
            a=sample[-1]
            s=rc_all(sample)[-1]
            phys=average_features(a,raw)
            if mode=='current':
                require(not np.array_equal(x['i'],a['i']) and x['qzero']!=a['qzero'],'no forcing change')
                require(np.array_equal(s[:cut+2],z[:cut+2]) and not np.array_equal(s,z),'RC prefix')
                # Transport path independence is separately tested by the solver.
                # Here make every downstream physical suffix inconsistent as well.
                for family in phys.values():
                    for quantity in family.values():
                        quantity[cut+2:]+=12.75
            else:
                require(np.array_equal(s,z),'first-zero or rest state mutation')
                if mode=='duration':require(a['final']<x['final'],'unchanged pause')
            y=forecasts(a,s,phys,fit)
            return a,s,y
        a,s,masked=isolated('volts')
        require(hash_payload(masked)==hash_payload(baseline),'suffix voltage leakage')
        b,s,short=isolated('duration')
        require(hash_payload(short)==hash_payload(baseline),'duration leakage')
        c,s,changed=isolated('current')
        def prefix(y):
            return {k:v[:cut+1] for k,(v,r) in y.items() if v is not None}
        require(hash_payload(prefix(changed))==hash_payload(prefix(baseline)),'future current leakage')
        rows.append(dict(pulse=p,loaded_checked_through_native_row_0_based=cut,models=len(baseline),
                         short_s=b['final']-b['zero'],altered_end_mAh=c['qzero'],
                         voltage_and_rest_match=hash_payload(baseline),current_prefix_match=hash_payload(prefix(baseline)),
                         zero_rc_state=hash_payload(z[1+len(x['t'])])))
    return dict(tests=['suffix voltage deletion','future current x1.137 and physical suffix offset',
                       'Pause shortened to about 361 s'],all_exact=True,rows=rows)

