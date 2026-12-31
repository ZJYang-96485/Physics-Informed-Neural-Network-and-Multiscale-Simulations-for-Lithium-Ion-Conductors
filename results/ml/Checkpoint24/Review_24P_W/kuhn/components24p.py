"""Export conditional voltage excesses, never a fitted residual or an observed target."""
from common24p import *

def components(records,O):
    import epredict,e24
    data=epredict.get_basis(records,'base',PHYS)
    arrays=[];initial=[]
    states=e24.rc_all(records)
    for j,x in enumerate(records):
        p=x['pulse']
        if p not in PICKS:continue
        n=len(x['t'])
        aux={}
        for name in PHYS:
            v,u=data[name][j]
            aux[name]=(v-u).mean(axis=0)
            require(np.array_equal(np.concatenate(x['excess'][name]),aux[name][1:]),'feature mismatch')
        initial.append(dict(pulse=p,**{k+'_pre':v[0] for k,v in aux.items()},
                            rc1_mA=states[j][0,0],rc3_mA=states[j][0,1]))
        for i in range(1,n+len(x['r'])+1):
            arrays.append(dict(pulse=p,phase='load' if i<=n else 'pause',index=(i-1 if i<=n else i-1-n),
                              **{k:v[i]-v[0] for k,v in aux.items()}))
    data={'components.csv.gz':table(arrays,'.10g'),'initial.csv':table(initial,'.17g',compress=False)}
    return data,dict(unit='mV',rows=len(arrays),phase_index={'load':'native Charge row','pause':'fixed_rest.csv.gz row per pulse'})

if __name__=='__main__':
    f,O,N=map(Path,sys.argv[1:4])
    check_inputs(f,O,N)
    import e24
    data,info=components(e24.replay(O/'electrode',f),O)
    print(info,len(data['components.csv.gz']))
    if len(sys.argv)>4:emit('components',data,info)
