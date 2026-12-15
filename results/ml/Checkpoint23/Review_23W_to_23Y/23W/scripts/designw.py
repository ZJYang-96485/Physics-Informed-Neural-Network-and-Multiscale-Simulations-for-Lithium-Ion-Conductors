from loading import *
from orientw import rotations
def parameters(r):
 return params(**{k:r[k] for k in ['ratio','beta','exchange','tau','rule'] if k in r})
def planned():
 out=[dict(key='nominal',variable='base',val=0.,**params())]
 for k,v in [('beta',[0.,.005,.01,.015,.02,.025,.03,.035,.04,.045,.05,.055,.12,.18]),('ratio',[1.,1.5,2.,4.,16.]),('tau',[0.,.012]),('exchange',[.5,2.])]:
    for x in v:out.append(dict(key=k+str(x),variable=k,val=x,**params(**{k:x})))
 for a in [1.5,8.]:
    for b in [.01,.18]:
        for t,e in [(0.,2.),(.012,.5)]:
            out.append(dict(key='mix'+str(len(out)),variable='interaction',val=0.,**params(ratio=a,beta=b,tau=t,exchange=e)))
 return out
def execute(job):
 group,r,i,seq=job;p=parameters(r);g=base(i)
 if 'draw' in r:g.R=rotations(list(map(int,r['draw'].split())))
 if 'permutation' in r:g.R=g.R[np.random.default_rng(r['permutation']).permutation(len(g.R))]
 if 'axis_seed' in r:
    axis=np.random.default_rng(r['axis_seed']).normal(size=(len(g.R),3))
    g.R=Rotation.from_rotvec(np.deg2rad(r['degrees'])*axis/np.linalg.norm(axis,axis=1)[:,None]).as_matrix()@g.R
 return stages(group,r,g,p,i,seq,True)
def proposed(group):
 ids=[9430,9548,12]
 if group in ['Nominal','HighRes']:
    allrows=planned() if group=='Nominal' else [r for r in planned() if r['key'] in ['nominal','beta0.0','beta0.02','beta0.18','ratio1.5','ratio4.0','ratio16.0','exchange0.5','exchange2.0']]
    jobs=[('Nominal',r,i,range(4 if group=='Nominal' else 7)) for r in allrows for i in ids+([34,32] if group=='Nominal' or r['key']=='nominal' else [])]
 if group in ['Texture','LowB','HighB']:
    jobs=[]
    for r in df('Reserved_Frames').to_dict('records'):
        i=int(r.pop('id'));r.update(rule='spectral',beta={'Texture':.06,'LowB':.01,'HighB':.18}[group])
        jobs.append((group,r,i,range(4)))
 if group=='Rotations':
    jobs=[]
    for j in range(8):
        for d in (3.,12.):
            for i in ids:jobs.append((group,dict(key=f'tilt{j}_{d}',degrees=d,axis_seed=40110+j,rule='spectral'),i,range(4)))
        for i in ids:jobs.append((group,dict(key=f'perm{j}',permutation=40190+j,rule='legacy'),i,range(4)))
 return jobs
if __name__=='__main__':
 group=sys.argv[1];jobs=proposed(group)
 if 'pilot' in sys.argv:
    for j in [0,1]:print({k:v for k,v in execute(jobs[j]).items() if k in ['id','fine_G','field','pulse_pass_3','peak_sd_3','wall_s','peak_MiB_3']},flush=True)
 else:
    batch(group,execute,jobs,int(sys.argv[2]) if len(sys.argv)>2 else 2)
