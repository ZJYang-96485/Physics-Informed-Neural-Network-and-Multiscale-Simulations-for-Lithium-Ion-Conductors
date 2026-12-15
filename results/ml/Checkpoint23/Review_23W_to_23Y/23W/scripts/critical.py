from cases import *
def checkcase(i,row,k):
 s=int(row['sample']);p={l:float(v) for l,v in row.items() if l!='sample'}
 g=family(base(i),p)
 v=steady(g,p,levels=(k,2*k))
 return dict(id=i,sample=s,**p,**v)
def launch(a):
 i,r,k=a
 return timejob(f'critical/{int(r["sample"])}_{i}_{k}',checkcase,i,r,k,need={3:4,4:6.5,5:8,6:7}[k])
if __name__=='__main__':
 rows=df('Recheck_Lock').to_dict('records')
 k=int(sys.argv[1]);jobs=[(i,r,k) for r in rows for i in [9430,9548]]
 if 'pilot' in sys.argv:print(launch(jobs[0]),flush=True)
 else:batch('Critical_'+str(16*k),launch,jobs,1 if k>=5 else 2)
