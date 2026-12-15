"""Reserved-EBSD one-factor extensions on the same base masks."""
from designw import *
def plan():
 jobs=[]
 for label0,e,tau in [('slow',.5,.003),('fast',2.,.003),('none',1.,0.),('strong',1.,.012)]:
    for r in df('Reserved_Frames').query('seed<30004').to_dict('records'):
        i=int(r.pop('id'));r.update(key=r['key']+'_'+label0,setting=label0,rule='spectral',exchange=e,tau=tau)
        jobs.append(('Interaction',r,i,range(4)))
 return jobs
if __name__=='__main__':batch('Interaction',execute,plan(),2)
