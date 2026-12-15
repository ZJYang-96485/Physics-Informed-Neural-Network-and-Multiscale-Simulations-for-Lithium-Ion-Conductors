from plates import *
def line(a,x,y,clear,c,l,m):
 a.plot(x,y,color=c,lw=1.8,marker=None,label=l)
 for state in [False,True]:
    sel=clear==state
    a.scatter(np.array(x)[sel],np.array(y)[sel],marker=m,s=35,edgecolor=c,facecolor=c if state else 'white',lw=1.45,zorder=4)
def draw():
 f,a=grid('The preferred particle depends on resistance and grain orientation','Filled symbols clear the movement check. Open symbols mark ties. Whiskers show summed changes under refinement.')
 panel(a[0],0,'Through-flow under two-cap drive')
 panel(a[1],1,'Uniformity during bath uptake')
 panel(a[2],2,'Low-resistance crossover')
 panel(a[3],3,'Reserved grain orientations')
 for ax in a:ax.axhline(0,color=grey,lw=.85,linestyle=(0,(3,3)))
 q=df('G_Spatial_Confirmation').query('ratio==8 and tau==.003')
 for k,c,l,m in [('advantage',teal,'V9548 − U12','o'),('through',blue,'V9430 − V9548','s')]:
    u=q[q.contrast==k].sort_values('beta')
    assert u.qualified.all()
    line(a[0],u.beta,u.gap,~u.tie,c,l,m)
 a[0].set(xlim=(-.009,.188),ylim=(-.007,.071),xticks=[0,.03,.06,.09,.12,.15,.18],yticks=[0,.02,.04,.06])
 a[0].legend(loc='upper left',handlelength=1.75)
 chart(a[0],r'Normal resistance $\beta$ (1)',r'Conductance gap $\Delta G^*$ (1)')
 q=df('Design_Pairs').query("study in ['Nominal','HighRes'] and beta==.06 and Bi==1 and tau==.003 and quantity=='peak_sd' and contrast=='through'")
 for k,c,l,m,shift in [('HighRes',blue,'32³ bath','s',1)]:
    h=q[q.study==k].sort_values('ratio')
    if h.empty:continue
    assert h.qualified.all()
    line(a[1],h.ratio,h.gap*1000,~h.tie,c,l,m)
    if k=='HighRes':
        a[1].errorbar(h.ratio,h.gap*1000,yerr=h.movement*1000,fmt='none',color=blue,elinewidth=1.05,capsize=3)
 a[1].set(xscale='log',xlim=(1.28,18.9),ylim=(-1,14),yticks=[0,3,6,9,12])
 a[1].set_xticks([1.5,2,4,8,16],['1.5','2','4','8','16'])
 a[1].text(.045,.85,'32³ bath, Δt* = 0.00125',transform=a[1].transAxes,size=9.5,weight='bold')
 chart(a[1],r'Bulk anisotropy $D_\mathrm{fast}/D_\mathrm{slow}$ (1)',r'Peak $\sigma_c$ gap ($10^{-3}$)',False)
 a[1].text(.045,.74,'V9430 − V9548',transform=a[1].transAxes,size=9,color=grey)
 z=df('Switch_Margin').query("hi==128 and beta<=.0101")
 left=a[2]
 for u,c,l,m in [(df('Endpoint_Margins'),rose,'160³','D')]:
    left.errorbar(u.beta*1e3,u.gap*1e3,yerr=u.movement*1e3,fmt='none',color=c,alpha=.65,lw=1.,capsize=2.5)
    line(left,u.beta*1e3,u.gap*1e3,u.clear,c,l,m)
 left.set(xlim=(-.48,10.5),ylim=(-2.35,3.15),xticks=np.arange(0,11,2))
 left.text(.04,.84,'128³ → 160³ scalar check',transform=left.transAxes,size=9.4,weight='bold')
 chart(left,r'Normal resistance $\beta$ ($10^{-3}$)',r'$G^*_{9430}-G^*_{9548}$ ($10^{-3}$)')
 v=df('Reserved_Cap_Comparison').pivot(index='rep',columns='contrast',values='gap')
 d=a[3];d.axvline(0,color=grey,lw=.85,ls=(0,(3,3)))
 m=df('Reserved_Cap_Comparison').pivot(index='rep',columns='contrast',values='movement')
 d.errorbar(v.advantage,v.through,xerr=m.advantage,yerr=m.through,fmt='none',color=grey,linewidth=1.)
 d.scatter(v.advantage,v.through,color=teal,s=44,edgecolor='white',lw=.65,zorder=4)
 d.set(xlim=(-.155,.155),ylim=(-.16,.16),xticks=[-.15,-.075,0,.075,.15],yticks=[-.15,-.075,0,.075,.15])
 chart(d,r'$G^*_{9548}-G^*_{\mathrm{U12}}$ (1)',r'$G^*_{9430}-G^*_{9548}$ (1)')
 d.text(.04,.079,'12 draws, 8× contrast',transform=d.transAxes,color=grey,size=9.1)
 save(f,'02_Design_Margins')
if __name__=='__main__':
 t=timer();draw();done('MarginFigure',t)
