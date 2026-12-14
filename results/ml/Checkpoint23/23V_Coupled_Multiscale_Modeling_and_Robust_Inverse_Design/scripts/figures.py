from art import *
from matplotlib.patches import Patch
def modelplots():
    f,a=panel('Most of the gain comes from correcting the coarse solution','40 held-out parent geometries    /    Target is dimensionless conductance on a 32³ grid    /    No fitted material kinetics',
        ['Ridge correction','Absolute prediction error','Paired benefit over ridge'])
    x=csv('Predictions').query("split=='test'");q=x[x.model=='contacts_ridge']
    xy(a[0],r'Reference $G_{32}$  (1)',r'Predicted $G_{32}$  (1)')
    lim=(.15,.65);a[0].plot(lim,lim,color=grey,lw=1.3,ls='--')
    a[0].scatter(q.truth,q.predicted,c='white',s=31,lw=1.2,edgecolor=teal)
    a[0].text(.95,.07,'MAE  0.00196',transform=a[0].transAxes,ha='right',weight='bold')
    a[0].set(xlim=lim,ylim=lim);a[0].set_aspect('equal')
    methods=['direct_GP','G8','offset','contacts_ridge','field_GP','field_XGB','messages','attention']
    names=['Direct GP','Coarse','Offset','Ridge','Field GP','Field XGB','Messages','Attention']
    chart(a[1]);a[1].set_xlabel(r'Absolute error in $G_{32}$  (1)')
    for j,key in enumerate(methods):
        u=x[x.model==key].error.abs().values;c=[grey,grey,blue,teal,orange,berry,blue,blue][j]
        a[1].plot(np.quantile(u,[.1,.9]),[j,j],color=c,lw=1.8);a[1].scatter(u.mean(),j,s=40,color=c,edgecolors='white',zorder=3)
    a[1].set(yticks=range(8),yticklabels=names,xscale='log',ylim=(7.6,-.65));a[1].yaxis.set_minor_locator(plt.NullLocator())
    chart(a[2]);h=csv('Paired_MAE').query("reference=='contacts_ridge'").set_index('model')
    a[2].axvline(0,ls='--',color=grey,lw=1)
    for j,k in enumerate(methods[4:]):
        r=h.loc[k];c=[orange,berry,blue,blue][j]
        a[2].plot(1000*r[['low','high']],[j,j],color=c,lw=2)
        a[2].scatter(r.improvement*1.e3,j,color=c,s=45,edgecolors='white',zorder=3)
    a[2].set(yticks=range(4),yticklabels=names[4:],ylim=(3.55,-.55),xlabel=r'MAE reduction  ($10^{-3}$)');a[2].yaxis.set_minor_locator(plt.NullLocator())
    save(f,'Machine_Learning','15_Residual_Models')
    f,a=panel('A change in mechanism exposes model dependence','Parent-grouped predictions    /    Intervals use 32 separate calibration parents    /    The channel benchmark uses axis-aligned grains',
         ['Learning curve','Mean absolute error × 10³','Coverage of 90% intervals'])
    z=csv('Learning_Curves');b=csv('Model_Comparison_Table')
    xy(a[0],'Training parents',r'MAE in $G_{32}$  ($10^{-3}$)')
    cols=['contacts_ridge','field_GP','field_XGB','attention'];names=['Ridge','GP','XGB','Attn.']
    fam=['test','morphology','orientation','interface','axial_channel'];rows=['Test','Shape','Texture','Interface','Channel']
    for m,c,name in zip(cols,[teal,orange,berry,blue],names):
        k=z[z.model==m]
        if len(k):line(a[0],k.n,k.test*1.e3,c,name)
    a[0].legend(loc='best');a[0].set_xticks([12,24,48,72,96])
    for ax,y,r,fmt,cm in [(a[1],'mae',(1.,8.),'{:.1f}',fire),(a[2],'coverage',(0,100),'{:.0f}%',cold)]:
        m=b.pivot(index='split',columns='model',values=y).loc[fam,cols]
        heat(ax,m.to_numpy()*(1000 if y=='mae' else 100),names,rows,cm,r,fmt)
    save(f,'Machine_Learning','16_Grouped_Transfer')
def searchplots():
    f,a=panel('Simple screening found the same finalists as Bayesian search','Four independent pools    /    Six common initial labels and ten additional evaluations per policy    /    All scores are simulation utilities',
         ['Best score by budget','First proposal gain','Area gain at round ten'])
    q=csv('Bayesian_Optimization_History')
    policies=['random','maximin','heuristic','EI','hybrid','coarse'];names=['Random','Maximin','Physics','EI','Hybrid','Coarse']
    colors=[grey,blue,gold,berry,orange,teal]
    xy(a[0],'Additional evaluations','Mean best score (1)')
    for j,k in enumerate([1,2]):
        chart(a[k]);a[k].set(yticks=range(6),yticklabels=names,ylim=(5.65,-.65),xlabel=['Score gain (1)','Dominated area gain (1)'][j])
        a[k].axvline(0,lw=.8,c=grey)
        a[k].yaxis.set_minor_locator(plt.NullLocator())
    for j,(p,c,lbl) in enumerate(zip(policies,colors,names)):
        m=q[q.policy==p].sort_values(['pool','round'])
        y=m.groupby('round').best.mean()
        line(a[0],y.index,y.values,c,lbl,mark=['s','o','^','s','o','D'][j],ls=['--','-.',':','--','-','-'][j])
        for k,(key,step) in enumerate([('best',1),('hv',10)]):
            ax=a[k+1];Y=m.pivot(index='pool',columns='round',values=key)
            data=Y[step]-Y[0]
            ax.scatter(data,j+np.linspace(-.16,.16,len(data)),color=c,s=22,alpha=.75,edgecolors='white',lw=.6)
            ax.scatter(data.mean(),j,color=navy,s=32,marker='D',lw=.6,edgecolors='white',zorder=3)
    a[0].set_xticks(range(0,11,2));a[0].legend(frameon=True,framealpha=.88,edgecolor='none',ncol=2,columnspacing=.6,handlelength=1.5,fontsize=8,loc='lower right')
    save(f,'Bayesian_Optimization','17_Acquisition')
    f,a=panel('V9430 leads in transport while U12 remains more uniform','Verified shortlist    /    All bounding lengths are 4 μm    /    Two driven caps for G and a separate finite-exchange bath for uptake',
          ['V9430  ·  through-flow','V9548  ·  through-flow','U12  ·  through-flow','Search trade-offs','Independent confirmation','Bath response at 32³'])
    for ax,i in zip(a[:3],[9430,9548,12]):
        d=load(label(i)+'_base');view(ax,d,'flux_magnitude');vtk(F/f'{label(i)}_steady16.vtk',d)
    w=csv('Candidate_Pareto_Front');u=w[~w.pareto];v=w[w.pareto]
    xy(a[3],r'Stressed $G_{32}$  (1)',r'Uptake time $t^*_{80}$  (1)')
    a[3].scatter(u.stress,u.t80,color='#a9c2ca',s=14,label='Dominated');a[3].scatter(v.stress,v.t80,c=teal,s=24,edgecolors='white',lw=.5,label='Five-objective front')
    a[3].legend(fontsize=8,loc='upper right')
    m=csv('Independent_Selection').pivot(index='id',columns='multiplier',values='G').sort_values(1,ascending=False)
    chart(a[4]);a[4].set(yticks=range(len(m)),yticklabels=[label(k) for k in m.index],xlabel=r'Independent $G_{64}$  (1)',ylim=(len(m)-.4,-.65))
    a[4].yaxis.set_minor_locator(plt.NullLocator())
    h=csv('Uptake_Audit').set_index('id')
    xy(a[5],r'Uptake time $t^*_{80}$  (1)',r'Peak spread $\sigma_{\max}$  (1)')
    a[5].set(xlim=(.300,.315),ylim=(.107,.124))
    for j,(i,row) in enumerate(m.iterrows()):
        c=candidates[i];a[4].plot([row[1],row[3]],[j,j],color=c,lw=2)
        a[4].scatter(row[1],j,color=c,s=38);a[4].scatter(row[3],j,facecolor='white',edgecolor=c,s=36,zorder=3)
        t=h.loc[i];a[5].scatter(t.t80,t.peak_sd,color=c,s=38,edgecolors='white',lw=.55)
        pos={9313:(6,-3),32:(-7,6),12:(-4,-11),9618:(3,6),9430:(-18,6),9548:(6,0),34:(-8,6)}[i]
        a[5].annotate(label(i),(t.t80,t.peak_sd),xytext=pos,textcoords='offset points',size=8.3,color=c)
    a[4].set_xlim(.465,.625);a[4].set_xlabel(r'$G_{64}$   (1)      ○ 3β₀    ● β₀')
    save(f,'Candidate_Comparisons','18_Flagship_Design')
def experimentplots():
    f,a=panel('The orientation test is sensitive to transport contrast','One NMC811 specimen    /    Ten draws per geometry, each tested twice    /    Reconstructions reuse measured orientations in synthetic grains',
         ['Measured axes','Low contrast  ·  r = 1.5','Admitted fields'])
    x=prev('EBSD_Grain_Parameter_Database').query("not edge_truncated")
    xy(a[0],r'Projection  $|\hat c\cdot\hat x|$  (1)','Section grains (count)')
    a[0].hist(x.cx.abs(),bins=np.arange(0,1.0001,.05),color=teal,edgecolor='white')
    a[0].set_ylim(0,120);a[0].text(.95,.91,f'{len(x):,} grains',transform=a[0].transAxes,ha='right')
    w=csv('Site5_Assignment')
    names=[12,34,9430,9548]
    chart(a[1]);a[1].set_ylabel(r'Admitted $G_{32}$  (1)')
    for i,key in enumerate(names):
        h=w[(w.id==key)&(w.ratio==1.5)].pivot(index='seed',columns='mode',values='fine_G')
        a[1].plot([i-.17,i+.17],h.values.T,color='#a9c6ce',lw=.85,zorder=1)
        for j,c in enumerate([navy,orange]):
            a[1].scatter([i-.17+.34*j]*len(h),h.iloc[:,j],color=c,s=14,edgecolor='white',lw=.4,zorder=2,label=['Drawn','Ranked'][j] if not i else None)
    a[1].set_xticks(range(4),[label(i) for i in names]);a[1].set_ylim(.46,.65)
    a[1].legend(ncol=2,loc='lower center',fontsize=8,handlelength=.8,columnspacing=1)
    m=w.groupby(['id','ratio']).field.sum().unstack().loc[names]
    heat(a[2],m.values,['r = 1.5','r = 8'],[label(i) for i in names],cold,(0,20),'{:.0f} / 20')
    save(f,'3D_Microstructures','13_Specimen_Transfer')
    f,a=panel('Crystal direction sets the tracer penetration scale','Near-stoichiometric LiCoO₂'+'    /    SIMS measurements from Uxa et al. (2023), Table 2    /    Slab calculations use 673.15 K',
        ['Temperature interpolation','900 s tracer exchange','Time to 80% exchange'])
    x=csv('Tracer_Allocation');fit=csv('Tracer_Holdout');w=csv('Tracer_Slab')
    xy(a[0],r'$10^3/T$  (K$^{-1}$)',r'Tracer $D$  (m$^2$ s$^{-1}$)')
    xy(a[1],'Full thickness (μm)','Tracer uptake fraction (1)')
    xy(a[2],'Full thickness (μm)',r'Exchange time $t_{80}$  (s)')
    for j,axis in enumerate(['ab','c']):
        z=x[x.direction==axis];r=fit[fit.axis==axis].iloc[0];c=[teal,orange][j];tag=['ab plane','c axis'][j]
        u=np.linspace(z.T_low.min(),z.T_low.max())
        a[0].plot(1e3/u,r.prefactor_m2_s*np.exp(-r.E_eV/(8.617333262e-5*u)),color=c,lw=1.6,label=tag)
        for k,v in z.groupby('held'):
            a[0].errorbar(1000/v.T_low,v.reported_value_low,v.s,fmt='o',color=c,capsize=2,mfc='white' if k else c,mew=1.15,ms=6)
        z=w[w.axis==axis]
        for ax,y,low,hi in [(a[1],'uptake900','ulo','uhi'),(a[2],'t80_s','tlo','thi')]:
            ax.fill_between(z.L_um,z[low],z[hi],alpha=.16,color=c,lw=0)
            line(ax,z.L_um,z[y],c,tag)
    for ax in [a[0],a[2]]:ax.set_yscale('log')
    a[1].set_ylim(-.045,1.06);a[1].legend(loc='upper right',fontsize=8)
    a[0].legend(loc='upper right',fontsize=8);a[2].axhline(900,lw=.9,color=grey,ls='--')
    a[2].text(7.8,290,'900 s',ha='right',color=grey,size=8.5)
    save(f,'Multiscale_Coupling','14_Tracer')
def stressplots():
    x=csv('Joint_Matched')
    clock=csv('Joint_Time_Audit')
    assert clock.pass_time.all() and clock.pass_spread.all()
    x=x.drop(columns=['t80','sd']).merge(clock[['id','sample','t80','peak_sd']].rename(columns={'peak_sd':'sd'}),on=['sample','id'],validate='one_to_one')
    f,a=panel('V9430 leads in 63 of 64 matched transport scenarios','Matched hypothetical combinations of resistance, sheet conductance, anisotropy, surface exchange and misorientation',
        ['U34 relative to U12','Directional conductance','Uptake and uniformity  ·  24³'])
    m=x.pivot(index='sample',columns='id',values='fine_G');b=x[x.id==34].set_index('sample').loc[m.index]
    xy(a[0],r'Normal resistance  $\beta$  (1)',r'$G_{34}-G_{12}$  (1)')
    a[0].axhline(0,color=grey,lw=1,ls='--')
    for sel,c,k in [(b.ratio<8,teal,'r < 8'),(b.ratio>=8,orange,'r ≥ 8')]:
        a[0].scatter(b.beta[sel],(m[34]-m[12])[sel],s=24,color=c,edgecolors='white',lw=.5,label=k)
    a[0].legend(loc='upper left',fontsize=8)
    w=m.median().sort_values(ascending=False)
    chart(a[1]);a[1].set(xlabel=r'$G_{32}$  (1)',yticks=range(len(w)),yticklabels=[label(i) for i in w.index],ylim=(len(w)-.5,-.6))
    a[1].yaxis.set_minor_locator(plt.NullLocator())
    xy(a[2],r'Scaled time $t^*_{80}$  (1)',r'Peak spread $\sigma_{\max}$  (1)')
    for j,i in enumerate(w.index):
        z=x[x.id==i];color=candidates[i]
        a[1].plot(z.fine_G.quantile([.05,.95]),[j,j],color=color,lw=1.3);a[1].plot(z.fine_G.quantile([.25,.75]),[j,j],color=color,lw=5)
        a[1].scatter(w[i],j,color='white',edgecolors=color,lw=1.6,zorder=5)
        if i in [12,34,9430]:a[2].scatter(z.t80,z.sd,color=color,s=15,edgecolor='white',lw=.4,alpha=.83,label=label(i))
    a[2].legend(loc='upper right',fontsize=8)
    save(f,'Candidate_Comparisons','12_Joint_Perturbations')
    f,a=panel('Spatial sensitivity differs between designs','Standard deviation across the same admitted parameter combinations    /    32³ responses averaged onto a 16³ grid    /    Unit driving only',
        ['U34  ·  concentration','U12  ·  concentration','V9430  ·  concentration','U34  ·  flux','U12  ·  flux','V9430  ·  flux'])
    data=[load(f'spread_{i}') for i in [34,12,9430]]
    for j,name in enumerate(['sd_c','sd_norm']):
        lim=0,np.ceil(100*max(z[name].max() for z in data))/100.
        for k,z in enumerate(data):view(a[3*j+k],z,name,lim,cold if not j else fire,[r'SD of $u$  (1)',r'SD of $|\mathbf{j}|$  (1)'][j])
    save(f,'Concentration_Fields','19_Spatial_Sensitivity')
if __name__=='__main__':
    t=timer();modelplots();searchplots();experimentplots()
    if (D/'Joint_Matched.csv').exists():stressplots()
    done('ArtB',t)
