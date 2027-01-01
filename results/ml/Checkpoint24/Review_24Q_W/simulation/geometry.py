from location import *
from assessment import check
import csv,io,itertools
ids=[48,240416,240415,240417]+json.loads((ROOT/'exposure.json').read_bytes())['selected']
rows=[];caps=[]
for p,d in itertools.product(ids,[0,1]):
 sh=patch(64,.5*d,p,'F','P')
 centers,axes=shape.sites(p)
 v=np.bincount(sh.grain,weights=sh.vol*64)
 a=sh.ext
 assert abs(v.sum()-V0)<1e-8
 for i in range(9):
  own=sh.grain[a[0]]==i
  rows.append(dict(parent=p,placement=d,mesh=64,grain=i,site_x_um=4*centers[i,0],site_y_um=4*centers[i,1],site_z_um=4*centers[i,2],
     F_slow='xyz'[axes['F'][i]],R_slow='xyz'[axes['R'][i]],volume_um3=v[i],volume_fraction=v[i]/V0,d_sphere_um=(6*v[i]/np.pi)**(1/3),
     outer_um2=a[1][own&~a[-1]].sum()*16,slot_um2=a[1][own&a[-1]].sum()*16))
for n,d,m in itertools.product([32,48,64],[0,1],'PN'):
 g=patch(n,.5*d,48,'F',m)
 caps.append(dict(n=n,placement=d,mask=m,area=g.active,**g.cap))
for file,values in [('grains.csv',rows),('caps.csv',caps)]:
 check(csv.DictReader((ROOT/file).read_text().splitlines()),values)
 print('reconstructed',file,len(values))
