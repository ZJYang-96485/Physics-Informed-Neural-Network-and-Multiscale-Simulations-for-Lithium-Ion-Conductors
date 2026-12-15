from plates import *
def audit():
 q=df('Orientation_Replay');loc=df('Orientation_Replay_Locations')
 f,ax=grid('Concentration bounds fail at the edges of the driven caps','Simulated 16³ → 32³ transfer     /     Site 5 and reserved orientations share one NMC811 section     /     Channels use separate synthetic parents')
 for i,h in enumerate(['Assignments passing all checks','First failure on 78 Site 5 draws','Distance from the failed trace','Change in conductance']):panel(ax[i],i,h)
 a=ax[0];groups=[('Site5',1.5),('Site5',8.),('reserved',8.),('channel',8.),('axial_channel',8.)]
 for l,(tag,col,sign) in enumerate([('legacy',rose,-1),('spectral',teal,1)]):
    for j,(g,r) in enumerate(groups):
        z=q[(q.rule==tag)&(q.cohort==g)&(q.ratio==r)];pos=j+sign*.19
        v=z.field.mean()*100
        a.bar(pos,v,width=.34,color=col,label=('Original' if l==0 else 'Revised') if j==0 else None)
        a.text(pos,v+3.5,str(int(z.field.sum())),size=8.6,ha='center',color=col,weight='bold')
 a.set_ylim(0,135);a.set_yticks([0,25,50,75,100]);a.set_xticks(range(5),['Site 5\n1.5× · 80','Site 5\n8× · 80','Reserved\n8× · 36','Oblique\n8× · 32','Aligned\n8× · 32'])
 chart(a,'Contrast and assignments (count)','Qualified assignments (%)',False);a.tick_params(axis='x',labelsize=8.2)
 a.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,1.00),fontsize=8.7)
 b=ax[1];z=loc.query("n==32 and entity=='trace' and rule=='legacy' and order=='first' and key.str.startswith('S_')")
 assert len(z)==78
 from cases import base
 m=base(9430).labels[0]>=0
 for y,w in np.argwhere(m):
    for i,j in [(1,0),(-1,0),(0,1),(0,-1)]:
        if not (0<=y+i<8 and 0<=w+j<8 and m[y+i,w+j]):
            u=np.array([y+.5+i/2,w+.5+j/2]);step=np.array([j,i])*.5
            b.plot(*np.array([u-step,u+step]).T/8,color=grey,lw=1,zorder=0)
 axy=z.groupby(['y','z']).size().reset_index(name='n');tab('Trace_Positions',axy)
 b.scatter(axy.y,axy.z,s=24*axy.n,c=rose,alpha=.79,edgecolor='white',lw=.55)
 b.set(xlim=(0,1),ylim=(0,1),xticks=np.arange(5)/4,yticks=np.arange(5)/4,aspect='equal')
 b.set_position([.551,.568,.31,.258])
 chart(b,r'Cap coordinate $y/L$ (1)',r'$z/L$ (1)')
 for n in [1,5,10]:b.scatter([],[],s=n*24,color=rose,alpha=.8,label=f'{n}')
 b.legend(title='Draws',loc='center left',bbox_to_anchor=(1.04,.65),title_fontsize=9.5,labelspacing=1.1)
 b.text(1.12,.16,'60 inlet\n18 outlet',transform=b.transAxes,size=9,color=grey)
 c=ax[2]
 for col,l,t in [(teal,'edge_distance_L','External edge'),(blue,'corner_distance_L','Corner'),(rose,'GB_distance_L','Grain boundary')]:
    x=np.sort(z[l]*32);c.step(np.r_[0,x,12],np.r_[0,np.arange(len(x))+1,len(x)]*100/len(x),where='post',color=col,label=t,lw=2)
 c.set(xlim=(0,12),ylim=(0,108),xticks=np.arange(0,13,2),yticks=np.arange(5)*25)
 chart(c,r'Nearest distance $d/h$ (voxel widths)','Cumulative share of draws (%)');c.legend(loc='lower right')
 d=ax[3];v=q.pivot(index='key',columns='rule',values='fine_G');v['diff']=100*(v.spectral/v.legacy-1)
 for j,(g,r) in enumerate(groups):
    s=q[(q.rule=='spectral')&(q.cohort==g)&(q.ratio==r)]
    x=np.sort(v.loc[s.key,'diff']);x0=np.linspace(-.21,.21,len(x))+j
    d.scatter(x0,x,s=10,color=blue,alpha=.53,edgecolor='none');d.plot([j-.27,j+.27],[np.median(x)]*2,lw=2.3,color=rose,solid_capstyle='butt')
 d.set_xticks(range(5),['Site 5\n1.5×','Site 5\n8×','Reserved\n8×','Oblique\n8×','Aligned\n8×'])
 d.set(ylim=(-.1,2.),yticks=np.arange(0,2.1,.5))
 chart(d,'Orientation cohort and contrast',r'$100\,(G_\mathrm{rev}/G_\mathrm{orig}-1)$ (%)',False)
 d.plot([],[],color=rose,lw=2,label='Median');d.legend(loc='upper left')
 save(f,'03_Orientation_Qualification')
def policies():
 f,a=grid('A small prediction error can still leave the design unresolved','Four simulation pools     /     48 test pairs     /     96 selectable pairs     /     Budgets include screening and calibration')
 for i,h in enumerate(['Prediction on untouched pairs','Numerically unsupported calls','Recovery of Pareto families','Final decisions at equal cost']):panel(a[i],i,h)
 q=df('Equal_CPU');z=df('Policy_Summary')
 styles=[('GP',teal,'o','GP'),('Small margin',gold,'^','Smallest margin'),('Coarse leader',blue,'s','Coarse leader')]
 v=q[(q.split=='test')&(q.policy=='GP')]
 for k,c,m,t in [('coarse',grey,'s','Coarse'),('offset',gold,'^','Offset'),('ridge',rose,'D','Ridge'),('GP',teal,'o','Field GP')]:
    g=v[v.model==k].groupby('budget_index').agg(cost=('budget','sum'),error=('mae','mean'))
    a[0].plot(g.cost,g.error*1e3,color=c,marker=m,label=t,lw=1.9,ms=6,mec='white',mew=.7)
 for pol,col,m,label in styles:
    h=z[z.policy==pol]
    for j,k in [(1,'unsupported'),(2,'pareto')]:
        a[j].plot(h.budget_s,h[k],marker=m,label=label,color=col,lw=1.8,ms=7 if pol=='GP' else 5.6,ls='--' if pol=='Small margin' else '-',mec='white',mew=.7)
 for j,ylab in enumerate([r'Paired-gap MAE ($10^{-3}$)','Unsupported calls (of 96)','Families recovered (of 11)']):
    chart(a[j],'Total CPU budget (s)',ylab)
 a[0].set(ylim=(1.24,1.98));a[0].legend(ncol=2,loc='upper left',columnspacing=1.2)
 a[1].set(ylim=(34,53));a[1].legend(loc='lower left',ncol=2,fontsize=8.2,columnspacing=.95)
 a[2].set(ylim=(-.48,11.5),yticks=[0,2,4,6,8,10]);a[2].legend(loc='upper left',fontsize=8.8)
 a[2].text(.96,.15,'Two policies found none',transform=a[2].transAxes,ha='right',size=9,color=grey)
 d=a[3];p=z[z.budget_index==4].set_index('policy').loc[[r[0] for r in styles]]
 x=np.arange(3);left=np.zeros(3)
 for tag,color,l in [('correct',teal,'Supported'),('unsupported',rose,'Unresolved'),('abstain',fog,'Abstained')]:
    h=p[tag].values;d.barh(x,h,left=left,color=color,height=.55,label=l)
    for j,y in enumerate(h):d.text(left[j]+y/2,j,str(y),ha='center',va='center',color='white' if tag!='abstain' else ink,weight='bold',size=9)
    left+=h
 assert (p.false==0).all() and (left==96).all()
 d.set_yticks(x,['GP','Smallest\nmargin','Coarse\nleader']);d.set(xlim=(0,96),xticks=np.arange(5)*24,ylim=(2.6,-1.13))
 d.legend(ncol=3,loc='upper center',columnspacing=.9,fontsize=8.4,handlelength=1.2)
 chart(d,'Pairs (count)','',False)
 save(f,'04_Prospective_Decisions')
if __name__=='__main__':
 t=timer();audit();policies();done('ReviewFigures',t)
