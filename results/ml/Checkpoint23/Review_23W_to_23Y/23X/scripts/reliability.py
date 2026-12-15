from figures import *
q=readtab('paired_design').query("quantity=='peak_sd' & beta==.06 & seed==-1").set_index('stage')
v=readtab('FV_contrast').iloc[0]
fig,(a,b)=plt.subplots(1,2,figsize=(8.3,3.7),gridspec_kw={'width_ratios':[1.04,1]});fig.subplots_adjust(top=.875,bottom=.245,left=.105,right=.96,wspace=.4)
title(a,'Nominal spread difference','a')
y=[3,2,1,0];vals=1000*np.array([q.loc['historical_path','gap'],q.loc['primary','gap'],q.loc['fine','gap'],v.gap64half])
err=1000*np.array([q.loc['historical_path','movement'],q.loc['primary','movement'],q.loc['fine','movement'],v.allowance])
a.axvspan(0,5,fc='#ecf4f3');a.axvline(0,color=grey,lw=1)
for x,i,e in zip(vals,y,err):
 a.errorbar(x,i,xerr=e,fmt='o',ms=6,color=teal if x>e else navy,mfc=teal if x>e else 'white',mew=1.35,capsize=3)
a.set(yticks=y,yticklabels=['32³ H','32³ P','48³','64³'],xlabel=r'$10^3\,(\sigma^{\rm peak}_{\rm V9548}-\sigma^{\rm peak}_{\rm U12})$',ylim=(-.55,3.54),xlim=(-1.22,4.85));a.tick_params(axis='y',length=0,pad=5)
a.xaxis.set_minor_locator(AutoMinorLocator(2));a.text(.91,.91,'U12 favored',color=teal,transform=a.transAxes,fontsize=8,ha='right')
title(b,'Worst shortfall by objective','b')
z=readtab('regret_summary')
for j,(i,name,color,s) in enumerate([(12,'U12',lilac,'^'),(9430,'V9430',blue,'s'),(9548,'V9548',orange,'o')]):
 u=z[z.id==i].set_index('quantity')
 def xy(k):return np.array([u.loc['G',k],1e3*u.loc['peak_sd',k]])
 p=xy('worst');e=np.stack([p-xy('excess'),xy('envelope')-p])
 b.errorbar(*p,xerr=e[:,0:1],yerr=e[:,1:2],fmt=s,mfc='white',mew=1.5,color=color,capsize=3,ms=7)
 b.annotate(name,p,xytext=(0,12 if j!=2 else -21),textcoords='offset points',ha='center',color=color,weight='bold',size=9)
b.set(xlim=(.047,.093),ylim=(0,30),xlabel=r'Conductance shortfall, $\Delta G^*$',ylabel=r'Spread shortfall, $10^3\,\Delta\sigma^{\rm peak}$')
b.set_xticks([.05,.06,.07,.08,.09]);minor(b)
fig.text(.5,.04,'H and P denote the historical and primary refinement paths. Lower shortfalls are preferable.',ha='center',fontsize=8.4)
savefig(fig,'S2_Robustness')

