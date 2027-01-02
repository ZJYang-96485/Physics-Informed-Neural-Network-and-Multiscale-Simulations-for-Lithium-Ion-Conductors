"""Secondary comparisons after release. Test locked predictions without tuning."""
from reduce import *
def post(folder):
 d=freeze(folder)
 pred=table(review/'tables/ml_predictions.csv')
 full=[];cases=[];local=[]
 for metric in sorted(panel.METRICS):
  for group in ('blind','shift'):
   z=[]
   for row in pred:
    if row['group']!=group or row['metric']!=metric:continue
    p=row['parent']
    parent=rp.read(folder,p+'_fine.rcpt')
    if not all((DATA/('ref_'+p+h+'.json')).exists() for h in 'AB'):continue
    checks=[load(DATA/('ref_'+p+h+'.json'))for h in 'AB']
    need(parent['predictions_locked']==d and all(a['fingerprint']==parent['grid_sha']for a in checks))
    endpoint=lambda w:panel.endpoint(w,metric)
    v={key:np.array([endpoint(a['runs'][key])for a in checks])for key in ('fine','fineHalf','third')}
    for key in ('coarse','half'):v[key]=np.array([endpoint(parent['arms'][h][key])for h in 'AB'])
    dif={k:u[0]-u[1]for k,u in v.items()}
    need(abs(dif['fine']-float(row['y']))<1e-9)
    err0=sum(abs(v['fine']-v['coarse'])+abs(v['coarse']-v['half']))
    err1=sum(abs(v['third']-v['fine'])+abs(v['fine']-v['fineHalf']))
    need(abs(err0-float(row['allowance']))<1e-9)
    case=dict(group=group,metric=metric,parent=p,**dif,bound12=err0,bound23=err1,
      paired12=abs(dif['fine']-dif['coarse']),paired23=abs(dif['third']-dif['fine']),
      time1=abs(dif['half']-dif['coarse']),time2=abs(dif['fineHalf']-dif['fine']))
    for k in METHODS:case[k]=float(row[k])
    cases.append(case);z.append(case)
   if not z:continue
   a=lambda k:np.array([v[k]for v in z])
   for target in ('fine','fineHalf','third'):
    err={m:abs(a(m)-a(target))for m in METHODS}
    best=min(METHODS[:3],key=lambda m:err[m].mean())
    g=err['geometry_ridge']
    full.append(dict(metric=metric,group=group,n=len(z),target=target,baseline=best,
      **{k:v.mean() for k,v in err.items()},wins=sum(g<err[best]),gain_pct=100*(1-g.mean()/err[best].mean()),
      gain=err[best].mean()-g.mean(),**{k:np.median(a(k))for k in ('bound12','bound23','paired12','paired23','time1','time2')},
      declining=sum(a('paired23')<a('paired12'))))
 for path in sorted(DATA.glob('ref_*.json')):
  z=load(path);p=z['case'];h=z['h'];fam=z['cohort']
  orig=rp.read(folder,p+'_fine.rcpt')['arms'][h]
  tail=lambda a,b:100*abs(a['events']['240']['top5_A_m2']/b['events']['240']['top5_A_m2']-1)
  for e in ('240','242'):
   x=orig['field_errors'][e];y=z['changes']['mesh23'][e];r=z['regions']['mesh23'][e]
   arms=z['runs']
   u=dict(group=fam,parent=p,h=h,event=e,cells=int(np.prod(z['shape'])),grains=len(z['axes']),
        gb=r['gb']['n'] if 'gb'in r else 0,gb_share=r.get('gb',{}).get('share',0),
        gb_zshare=r.get('gb',{}).get('share_z',0),skin_zshare=r['reacting']['share_z'],zGBarea=arms['fine']['audit']['gb_z_um2'],
        peak12=tail(orig['coarse'],orig['fine']),peak23=tail(arms['fine'],arms['third']))
   for name,item in [('12',x),('23',y)]:
    u.update({'E'+name:item['vector_error_pct'],'ang'+name:item['mean_angle_deg'],'Z'+name:item['xyz_error_pct'][2],
      'er'+name:item['vector_rms_error'],**{c+name:val for c,val in zip('xyz',item['xyz_rms_error'])}})
   local.append(u)
 return dict(compared=csvout(cases),sensitivity=csvout(full),local=csvout(local))
if __name__=='__main__':emit(post(review/'receipts'))
