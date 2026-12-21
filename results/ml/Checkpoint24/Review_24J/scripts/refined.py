from fig_science import *
def refine():
 a,b=[get(k+'/Mechanism') for k in ['primary','extension']]
 c=a.merge(b,on=['cohort','hist','parent','t'],suffixes=('','_192'),validate='one_to_one')
 assert c.complete.all() and c.complete_192.all()
 assert np.allclose(c.candidate,c.candidate_192)
 c['change']=c.reference_192-c.reference
 c['allowance_ratio']=c.a_192/c.a
 c.to_csv(R/'Refinement.csv',index=False)
 print(c[['parent','hist','n','reference','a','reference_192','a_192','resolved_192']].round(3).to_string(index=False))
 # D48 is the only certified level order reversal on the primary arms.
 y=get('primary/Ordering').query("target=='ext_lag' and t==900 and resolved and not hit")
 assert len(y)==2 and set(y.parent)=={'D48'}
 p=get('primary/Grids.csv.gz')
 f=pd.read_csv(F/'forecasts/Forecasts.csv')
 d=pd.concat([f,p]).query("parent=='D48' and t==900").pivot(index=['hist','n','dt'],columns=['texture','form'],values='ext_lag')
 x=(d.F.b-d.R.o).rename('diff').reset_index()
 x.to_csv(R/'D48_order.csv',index=False)
 fig,axs=plt.subplots(1,3,figsize=(9.6,3.86))
 fig.subplots_adjust(left=.085,right=.986,bottom=.258,top=.886,wspace=.38)
 for j,parent in enumerate(['D47','D51']):
  ax=axs[j];u=c.query("parent==@parent").set_index('hist').loc[['Rb','M']]
  ax.axhline(0,color=gray,ls='--',lw=1)
  for dx,k,m,col in [(-.12,'','o',ink),(.12,'_192','s',teal)]:
   ax.errorbar(np.arange(2)+dx,u['reference'+k],u['a'+k],fmt=m,mfc='white',mec=col,ms=6,mew=1.5,lw=1.6,color=col,capsize=3.4)
  label(ax,j,parent+'   /   interaction')
  ax.set_xlim(-.48,1.48);ax.set_xticks([0,1],['Rb','M']);ax.tick_params(axis='x',top=False,direction='out')
  ax.set_ylabel('Interaction'+unit);ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(2))
 ax=axs[2];ax.axhline(0,color=gray,ls='--',lw=1)
 for h,co,m in [('Rb',cobalt,'^'),('M',red,'D')]:
  v=x.query('hist==@h and dt==5')
  ax.plot(v.n,v['diff'],color=co,marker=m,ms=6,ls='-' if h=='Rb' else '--',mfc='white' if h=='Rb' else co)
 ax.set_xticks([32,96,128,160]);ax.set_ylabel(r'$L_{\rm FB}-L_{\rm RO}$'+unit);ax.set_xlabel('Grid cells per side');label(ax,2,'D48   /   order reversal')
 showlegend(fig,['Registered','192³ follow-up','Rb, 5 s','M, 5 s'],[ink,teal,cobalt,red],['o','s','^','D'])
 finish(fig,'16_Refinement',{'_interaction':c,'_reversal':x})
if __name__=='__main__':refine()
