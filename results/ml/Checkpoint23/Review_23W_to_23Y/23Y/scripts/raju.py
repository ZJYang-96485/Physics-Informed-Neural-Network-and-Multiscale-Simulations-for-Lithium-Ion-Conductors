"""Retrospective Fig 3c. Pixel centers at native embedded resolution, read manually.
First four columns x0, x1, y at 1e-11 and y at 1e-7. Only colored upper D series as identified by axis arrows.
"""
from core import *
import pandas as pd,numpy as np
from PIL import Image
Z=B/'source'
params={
 'charge_SC':(701,964,199,63,[(710,85),(727,79),(736,74),(745,64),(754,60),(763,56),(772,59),(789,57),(806,55),(841,50),(868,50),(894,49),(930,43)]),
 'charge_PC':(697,960,432,295,[(708,343),(737,342),(766,325),(795,308),(824,294),(853,287),(883,286),(912,294)]),
 'discharge_SC':(1328,1065,201,65,[(1097,51),(1108,51),(1118,51),(1129,50),(1151,51),(1173,52),(1195,51),(1218,55),(1240,60),(1262,59),(1284,57),(1306,54)]),
 'discharge_PC':(1329,1066,430,294,[(1101,289),(1121,286),(1155,288),(1188,292),(1220,301),(1253,298),(1290,321),(1318,371)])}
def main():
 img=np.asarray(Image.open(B/'Raju_p6.png').convert('RGB')).astype(int);assert img.shape==(748,1380,3)
 rows=[];pairs=[]
 for k,(x0,x1,y0,y1,pts) in params.items():
  for x,y in pts:
   branch,cls=k.split('_')
   # 0.8 is leftmost major tick on the discharge panels. Right frame is x=0. Printed 0.1 intervals are ~32.8 pixels.
   a=(x-x0)/(x1-x0)*(1 if branch=='charge' else .8)
   b=-11+4*(y-y0)/(y1-y0);step=int(round(a*20));group=step/20
   block=img[y-2:y+3,x-2:x+3];mask=(block[:,:,2]-block[:,:,1]>48)&(block[:,:,1]<102) if cls=='SC' else (block[:,:,0]-block[:,:,1]>34)&(block[:,:,2]-block[:,:,1]>33)&(block[:,:,1]<110)
   # PC discharge drops into the crossing on the right and a second series. Reject both ambiguous points. First PC charge and SC discharge marks at frame are kept only for inventory.
   outside=abs(a-group)>.02
   ambiguous=(k=='discharge_PC' and x>=1290) or (k=='charge_SC' and x in (727,736)) or (k=='charge_PC' and x==766) or (k=='discharge_SC' and x==1306)
   reason='overlap' if ambiguous else 'weak color' if mask.sum()<6 else 'outside 0.02' if outside else ''
   rows.append(dict(branch=branch,cls=cls,pixel_x=x,pixel_y=y,color_pixels=int(mask.sum()),x_removed=a,slot=group,dist=abs(a-group),logD_axis=b,err=20/abs(y1-y0),reason=reason))
 q=pd.DataFrame(rows)
 for (br,g),ix in q[q.reason==''].groupby(['branch','slot']).groups.items():
  sub=q.loc[ix]
  if sub.cls.nunique()!=2:q.loc[ix,'reason']='unmatched';continue
  # At most one mark in either class per step. Require actual pair separation <=0.02.
  ids=sub.sort_values(['dist','pixel_x']).drop_duplicates('cls').set_index('cls',drop=False)
  a=ids.loc['SC'];b=ids.loc['PC']
  if abs(a.x_removed-b.x_removed)>.02:q.loc[ix,'reason']='pair separation';continue
  q.loc[ix,'reason']='redundant'
  q.loc[(q.branch==br)&(q.pixel_x.isin([a.pixel_x,b.pixel_x]))&(q.slot==g),'reason']='matched'
  delta=a.logD_axis-b.logD_axis;err=a.err+b.err
  pairs.append(dict(branch=br,slot=g,x_SC=a.x_removed,x_PC=b.x_removed,axis_SC=a.logD_axis,axis_PC=b.logD_axis,difference_dex=delta,half_width=err,low=delta-err,high=delta+err,axis_resolved=abs(delta)>err,zero_control=0.))
 q.to_csv(D/'Raju_marker_ledger.csv',index=False);p=pd.DataFrame(pairs);p.to_csv(D/'Raju_contrasts.csv',index=False)
 print(q.groupby(['branch','cls']).color_pixels.min());print(p[['branch','slot','difference_dex','axis_resolved']].round(3).to_string(index=False))
 save(L/'raju.json',dict(utc=stamp(),pdf=sha(Z/'Raju.pdf'),native_page6=sha(B/'Raju_p6.png'),manual_centers=sha(S/'raju.py'),registration=sha(K/'optical.json'),caveat='The horizontal axis is fraction x removed (0 to 1 or 0.8 to 0), not percent itself. Matched intervals of .05 in x. As-printed log ordinate only. Potential axis not a per-point OCP map.'))
if __name__=='__main__':main()
