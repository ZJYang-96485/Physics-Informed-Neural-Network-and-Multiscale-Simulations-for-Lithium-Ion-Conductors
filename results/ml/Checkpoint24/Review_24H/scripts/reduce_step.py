from junction import *
verify(B/'followup.json')
d=[];f=[];move=[]
for inc in [0,1]:
 for n in [4,8,16]:
  m=build(n,inc,0,.4)
  prev=None
  for t in [.005,.0025,.00125,.000625]:
   r,s,x=solve(m,n,inc,0,.4,t,1)
   d.append(r);f+=s
   if prev is not None:
    a,y=prev.reshape(-1,4),x.reshape(-1,4)
    move.append(dict(n=n,tilted=inc,step=t,**compare(a,y,np.ones(len(a))),**deciles(a,y),rate=np.log2(d[-2]['trace_test']/r['trace_test'])))
   prev=x
  print(n,inc,d[-1]['trace_test'],flush=True)
  table(R/'Junction_refined.csv',d);table(R/'Junction_refined_sides.csv',f);table(R/'Junction_refined_moves.csv',move)
