from charts import *
def paired_axis(a,xs,labels,colors):
 pos=np.arange(len(labels))
 for i,d in enumerate(xs):
  a.scatter(i+np.linspace(-.19,.19,len(d)),d,marker='o',fc='white',ec=colors[i],lw=1.3,s=30,zorder=3)
  a.plot([i-.25,i+.25],np.repeat(np.median(d),2),color=colors[i],lw=2.4)
 a.set(xticks=pos,xticklabels=labels,xlim=(-.55,len(xs)-.45))
 a.yaxis.set_minor_locator(AutoMinorLocator(2))
def factorial():
 q=df('factorial');q=q[q.selected]
 f,(a,b)=canvas(1,2,10.6,4.7,'Both sides of the comparison must describe the same particle','Development simulations   /   three networks, two textures each   /   900 s   /   points show texture cases, bars show medians',bottom=.20,top=.74,space=.28)
 xs=[];names=[]
 for ref in ('legacy','fix'):
  for method in ('direct64','coupled','matched64'):
   z=q[(q.reference==ref)&(q.method==method)]
   xs.append(100*z.groupby('p').conservative.max().values);names.append(dict(direct64='Direct',coupled='Coupled',matched64='Matched')[method])
 paired_axis(a,xs,names,[blue,warm,teal]*2)
 a.axhline(10,ls=(0,(4,3)),color=ink,lw=1)
 a.axvline(2.5,color=light,ls='--',lw=1);a.set(ylabel='Worse of full and near-slot bounds (%)',ylim=(0,31))
 a.tick_params(axis='x',labelsize=8.5)
 a.text(1,28,'Rasterized reference',ha='center',size=9.4,weight='bold')
 a.text(4,28,'Fixed reference',ha='center',size=9.4,weight='bold')
 panel(a,'a   Two reference geometries')
 d=q[(q.region=='near')&(q.method=='direct64')]
 x=d[d.reference=='legacy'].set_index('p').sort_index();y=d[d.reference=='fix'].set_index('p').sort_index();k=np.arange(len(x))
 for i,(l,r)in enumerate(zip(x.mesh,y.mesh)):b.plot([i-.085,i+.085],[l*1000,r*1000],color=light,lw=1.8)
 for dx,v,mark,col,label in [(-.085,x,'o',blue,'Rasterized'),(.085,y,'s',teal,'Fixed')]:
  b.scatter(k+dx,v.mesh*1000,marker=mark,edgecolor='white',facecolor=col,s=52,zorder=2,label=label)
 b.set(xticks=k,xticklabels=x.index,ylim=(0,max(x.mesh)*1250),ylabel=r'Mesh change ($10^{-3}$ '+flux+')',xlabel='Network and texture')
 b.legend(loc='upper right',ncol=2,handletextpad=.2,columnspacing=.9)
 b.yaxis.set_minor_locator(AutoMinorLocator(2));panel(b,'b   Near-slot reference motion')
 save(f,'02_geometry','**Holding the same voxelized particle fixed changes the decision.** a, Larger of the two conservative relative vector bounds, evaluated on the selected pair for each reference. Dashed horizontal line marks 10%. Direct uses original 64³ geometry. Coupled re-equilibrates the 64³ geometry at 128³ and fails the frozen-current requirement. Matched uses fixed 32³ labels on 64³. It was added after D112F inspection. b, Volume-weighted near-slot RMS movement of H between nominal mesh levels. Each connector holds the network and texture constant. Six cases derive from three development networks. The fixed reference isolates numerical error on its chosen shape. Source is results/factorial.csv.')
def walls():
 q=df('known_quarter');q=q[q.t==900].sort_values('p')
 z=df('known_offsets');z=z[(z.t==900)&(z.regime=='independent')&(z.limit==25)].set_index('p').loc[q.p]
 f,(a,b)=canvas(1,2,10.6,4.7,'Partial access weakens the projected concentration signal','Exposed simulations   /   three networks, two textures   /   900 s   /   100 nm FWHM   /   49 independent offset pairs per case',bottom=.19,top=.74,space=.27)
 for k,ax in enumerate([a,b]):
  idx=np.arange(len(q));x,y=[(q.open,q.quarter),(z.margin,q.quarter_margin)][k]
  ax.axhline(0,color=ink,lw=.85,ls='--')
  ax.vlines(idx,np.array(y),np.array(x),color=light,lw=2)
  ax.scatter(idx,x,s=48,color=blue,label='Open',zorder=3)
  ax.scatter(idx,y,s=44,marker='D',color=warm,label='Quarter',zorder=3)
  ax.set(xticks=idx,xticklabels=q.p,xlabel='Network and texture',ylabel=['Unshifted $\\Delta S$ ('+conc+')','Minimum margin ('+conc+')'][k],ylim=[(-9,188),(-63,188)][k])
  ax.yaxis.set_minor_locator(AutoMinorLocator(2))
  if not k:ax.legend(loc='upper center',ncol=2,handletextpad=.15)
  panel(ax,['a   Contrast relative to the blocked slot','b   Sensitivity to registration'][k])
 b.text(.03,.92,'Negative margins are unresolved',transform=b.transAxes,size=9,color=grey)
 save(f,'03_access','**Imaging sensitivity to wall exchange.** a, Projected near-minus-far concentration difference between histories, relative to the blocked-wall difference. b, Smallest sign-preserving contrast after mesh, time and independent offset allowances. The nominal 160³ field is compared with both 128³ time steps. Offsets apply only to M, with Rb fixed. Quarter exchange is a sensitivity on previously seen geometries. Negative minima rule out a robust signal on this finite screen. This is a synthetic imaging calculation. Sources are results/known_quarter.csv and known_offsets.csv.')
if __name__=='__main__':factorial();walls()
