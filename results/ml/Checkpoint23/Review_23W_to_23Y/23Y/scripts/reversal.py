from figs import *
def reversal():
 v=readtab('second_margins').query("phase=='reserved'").copy()
 v=v.merge(readtab('texture_effects')[['block','level','projection']],left_on=['block','rn_level'],right_on=['block','level'])
 levels=['one_third','reference','triple']
 d=v.pivot(index='block',columns='rn_level',values='decision')
 picked=d.index[(d.one_third=='negative')&(d.triple=='positive')]
 assert len(picked)==5
 fig=plt.figure(figsize=(7.9,3.96))
 gs=fig.add_gridspec(1,2,left=.103,right=.969,top=.86,bottom=.25,wspace=.31)
 a,b=[fig.add_subplot(u) for u in gs]
 a.axhline(0,color=ink,lw=.9);b.axvline(0,color=ink,lw=.9)
 for bl,group in v.groupby('block'):
  c=group.set_index('rn_level').loc[levels]
  a.plot(1000*c.projection,1000*c.gap,lw=.75,color='#bfccd1',zorder=1)
 for j,(level,col,m,lab) in enumerate(zip(levels,[orange,teal,blue],['v','o','^'],['0.02','0.06','0.18'])):
  u=v[v.rn_level==level]
  a.plot(1000*u.projection,1000*u.gap,ls='',marker=m,ms=4.4,mfc='white',mew=1.1,mec=col,label=r'$\beta = '+lab+'$',zorder=2)
  z=u.set_index('block').loc[picked]
  b.errorbar(1000*z.gap,np.arange(len(z))+(j-1)*.225,xerr=1000*z.movement,color=col,fmt=m,mfc='white',ms=4.5,mew=1.1,lw=1.2,capsize=2,zorder=3)
 a.set(xlabel=r'$10^3\,\Delta (D_{xx}/D_0)$ (−)',ylabel=r'$10^3\,\Delta G^*$ (−)',xlim=(-61,31),ylim=(-85,80),xticks=[-60,-40,-20,0,20])
 frame(a);title(a,'Texture and resistance','a')
 b.set(yticks=range(len(picked)),yticklabels=picked,ylim=(-.60,4.87),xlim=(-36,36),xticks=[-30,-15,0,15,30],xlabel=r'$10^3\,\Delta G^*$ (−)')
 b.xaxis.set_minor_locator(AutoMinorLocator(3));b.tick_params(axis='y',which='both',length=0,pad=6)
 for j in range(4):b.axhline(j+.5,color='#e4ebee',lw=.7,zorder=-1)
 b.text(-18,4.53,'V9548 leads',color=ink,fontsize=8,ha='center')
 b.text(18,4.53,'V9430 leads',color=ink,fontsize=8,ha='center')
 title(b,'Five ranking reversals','b')
 fig.legend(*a.get_legend_handles_labels(),loc='lower center',ncol=3,bbox_to_anchor=(.52,.005),handlelength=1.,handletextpad=.45)
 savefig(fig,'09_Paired_reversals')
if __name__=='__main__':reversal()

