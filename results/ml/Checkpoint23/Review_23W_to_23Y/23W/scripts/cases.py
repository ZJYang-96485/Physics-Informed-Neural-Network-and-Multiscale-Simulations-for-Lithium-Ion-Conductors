from setupw import *
from powerw import guard,stamp
from src.cathode_transport.coupled.transport import *
from src.cathode_transport.design.library import frame
from src.cathode_transport.fields.hybrid import B
from concurrent.futures import ProcessPoolExecutor
import psutil,hashlib
def base(i):
 g,_=design(i,shape=['equiaxed','axial','radial'][i%3],texture=['mixed','radial','random','aligned','transverse'][i%5],crack=0) if i>=60 else design(i)
 if i>=60:g.L_um=4.;g.parent='V'+str(i)
 return g
def params(**kw):return dict(dict(beta=.06,tau=.003,exchange=1.,ratio=8.),**kw)
def waitmem(need=3):
 guard()
 while psutil.virtual_memory().available/2**30<need:time.sleep(12);guard()
def cast(x):
 if isinstance(x,np.generic):return x.item()
 if isinstance(x,Path):return str(x)
 raise TypeError(type(x))
def write(path,obj):atomic_json(path,json.loads(json.dumps(obj,default=cast)))
def timejob(path,fun,*args,need=3):
 path=R/(path+'.json')
 if path.exists():return json.loads(path.read_text())
 waitmem(need);t=timer();start=stamp()
 try:result=fun(*args)
 except Exception as ex:
    write(L/f'failure_{path.stem}_{time.time_ns()}.json',dict(error=str(ex),started=start,wall_s=time.perf_counter()-t[0],cpu_s=time.process_time()-t[1]));raise
 result.update(started=start,ended=stamp(),wall_s=time.perf_counter()-t[0],cpu_s=time.process_time()-t[1],peak_MiB=psutil.Process().memory_info().peak_wset/2**20)
 write(path,result);return json.loads(path.read_text())
def batch(name,func,jobs,workers=2):
 t=timer();rows=[]
 with ProcessPoolExecutor(workers) as pool:
    for a in pool.map(func,jobs):
        rows.append(a)
        if len(rows)%10==0:print(name,len(rows),len(jobs),round(time.perf_counter()-t[0],1),flush=True)
 tab(name,rows);done(name,t,n=len(rows),worker_cpu_s=sum(x['cpu_s'] for x in rows))
 return rows
