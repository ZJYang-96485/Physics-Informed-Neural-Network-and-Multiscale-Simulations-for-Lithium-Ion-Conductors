"""Post-exposure convention audit. The original scored test is retained separately."""
from optical import *
from PIL import Image
from scipy.stats import spearmanr
im=np.array(Image.open(Z/'Pandya_Fig4.png').convert('RGB')).astype(float)
assert im.shape[:2]==(2400,1777) or 1700<im.shape[1]<1800
# Published extent from tick spacing (0,20,40 / 0,50,100 / 0,100,200 minutes)
# x coordinates of image regions, followed by positions of two labeled ticks
axes=[(114,566,116,492,40),(644,1097,646,1017,100),(1182,1635,1184,1572,200)]
def check():
 rows=[];traces=[];confirm=[]
 # Independently compare source z/t row order with printed red-minus-blue at cell centres. Black dashes excluded.
 for (key,rate,m,n),(left,right,x0,x1,v) in zip(stages,axes):
  a=pd.read_csv(D/f'profile_{key}.csv').values
  p=np.array([[im[int(383+296*(i+.5)/10),int(left+(right-left)*(j+.5)/n)] for j in range(n)] for i in range(10)])
  valid=p.sum(2)>125;delta=p[:,:,0]-p[:,:,2]
  span=(right-left)*v/(x1-x0)
  confirm.append(dict(key=key,printed_um=5,readme_um=8,printed_approx_min=span,readme_min=m,sampled=valid.sum(),rho=spearmanr(a[valid],delta[valid]).statistic,depth_reverse=spearmanr(a[::-1][valid],delta[valid]).statistic,column_reverse=spearmanr(a[:,::-1][valid],delta[valid]).statistic))
  # Observational branch signs as in published normalized intensity, not bulk lithium concentration.
  t=np.linspace(0,span,n)
  for l,b in [('observation',a),('uniform',np.tile(2*np.abs(2*t/span-1)-1,(10,1)))]:
   # sign-invert only for crossing detection, keep archive sign for displays
   rows+=stat(t,-b,key,l,rate,D_um2_s=0,fwhm_um=0,n=0);traces+=obs(t,b,key,l,rate,D_um2_s=0,fwhm_um=0,n=0)
  # scale 8→5 µm by multiplying diffusivity by (8/5)^2 and PSF by 8/5
  for d,f,N in list(product([.005,.01,.02],[.5,.841,1.3],[160]))+[(.01,.841,320)]:
   b=slab(t,d*(8/5)**2,f*8/5,N)
   opt=dict(D_um2_s=d,fwhm_um=f,n=N)
   rows+=stat(t,b,key,'slab',rate,**opt);traces+=obs(t,-b,key,'slab',rate,**opt)
 pd.DataFrame(confirm).to_csv(D/'optical_axes.csv',index=False)
 pd.DataFrame(rows).to_csv(D/'retrospective_delays.csv',index=False)
 pd.DataFrame(traces).to_csv(D/'retrospective_depth.csv',index=False)
 print(pd.DataFrame(confirm).round(3).to_string(index=False))
 z=pd.DataFrame(rows);w=z[z.source=='observation'];k=w.query("shift==0 and rim==2").copy()
 k['delay_frames']=k.delay_min/k.sample_min;k['resolution']=np.where(k.delay_frames.abs()<1,'unresolved',np.where(k.delay_frames>0,'outer first','core first'));k.loc[k.delay_frames.isna(),'resolution']='missing'
 print(k[['rate','branch','delay_frames','resolution']].round(2).to_string(index=False))
 q=w.groupby(['rate','branch']).delay_min.agg(['min','max','count']).reset_index()
 k=k.merge(q);k['frozen_order']=pd.read_csv(D/'predicted_delay.csv').query("shift==0 and rim==2 and n==160 and fwhm_um==.841 and D_um2_s==.01").delay_min.values
 k['sustained_edge_first']=(k['min']>=k.sample_min)&(k['count']==4)
 k.to_csv(D/'optical_summary.csv',index=False)
 save(L/'spatial_reconciliation.json',dict(utc=stamp(),prelock=sha(K/'optical.json'),published=sha(Z/'Pandya_Fig4.png'),decision='Exploratory only after the frozen sign failed. Preserve unharmonized results and alternate axis basis. No time fit or assignment of absolute concentrations.'))
if __name__=='__main__':check()
