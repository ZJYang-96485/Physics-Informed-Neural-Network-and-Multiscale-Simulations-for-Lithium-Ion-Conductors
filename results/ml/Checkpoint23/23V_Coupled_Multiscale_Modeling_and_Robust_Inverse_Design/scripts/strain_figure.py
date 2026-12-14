from art import *
def lattice():
 t=timer()
 f,a=panel('How local stability and layer spacing affect a basal jump','Li₀.₇₅CoO₂    /    A single Li is displaced in a fixed host at 2 × 2 × 2 k points. Spacing tests at 4 × 4 × 2 compare fixed and relaxed hosts.',
    ['Frozen-host displacements','Li curvature eigenvalues','Constrained bridge energy'])
 p=csv('Li_Displacements')
 xy(a[0],'Displacement from bridge  (Å)','Energy change  (meV)')
 for j,col in enumerate([teal,orange,blue]):
    q=p.query("site=='bridge' and axis==@j").sort_values('sign')
    line(a[0],[-.055,0,.055],[q.iloc[0].delta_eV*1e3,0,q.iloc[1].delta_eV*1e3],col,'xyz'[j],['o','s','D'][j])
 a[0].legend(ncol=3,fontsize=8,handlelength=1.25,columnspacing=.8,loc='upper center')
 a[0].set_ylim(-6,34);a[0].set_xticks([-.055,0,.055],['−0.055','0','0.055'])
 curv=csv('Frozen_Host_Curvature');ax=a[1];chart(ax)
 ax.axhline(0,c=ink,lw=.8)
 for j,(site,col) in enumerate([('site',teal),('bridge',orange)]):
    r=curv.query('site==@site').iloc[0];vals=[r.eig_min,r.eig_mid,r.eig_max]
    ax.bar(np.arange(3)+.32*(j-.5),vals,color=col,width=.28,label=site.capitalize())
 ax.set(xticks=[0,1,2],xticklabels=['1','2','3'],xlabel='Ordered Li mode index',ylabel=r'Curvature  (eV Å$^{-2}$)')
 ax.legend(loc='upper left')
 z=csv('Layer_Spacing').query("kind=='bridge'").sort_values('c_strain')
 q=csv('Affine_Strain').query("kind=='bridge'").sort_values('c_strain')
 assert len(z)==3
 base=z.query("c_strain==0").delta_eV.iloc[0]
 a[2].plot([-2,0,2],[q.delta_eV.iloc[0],base,q.delta_eV.iloc[1]],c=blue,marker='o',ms=8,mfc='white',ls='--',lw=.9,label='Fractional sites fixed')
 fixed=csv('Layer_Spacing').query("c_strain==0")
 vol=float(abs(np.linalg.det(load('vacancy')['cell_A'])))
 from_stress=-(fixed.sigma_zz_QE_kbar.iloc[1]-fixed.sigma_zz_QE_kbar.iloc[0])*vol/1602.176634
 from_energy=np.diff(q.delta_eV)[0]/.04
 tab('Stress_Derivative',[dict(volume_A3=vol,stress_eV_per_strain=from_stress,finite_difference_eV_per_strain=from_energy,absolute_difference=abs(from_stress-from_energy),relaxed_eV_per_strain=(z.delta_eV.iloc[-1]-z.delta_eV.iloc[0])/.04)])
 xy(a[2],'Change in c spacing  (%)','Energy above site  (eV)')
 line(a[2],100*z.c_strain,z.delta_eV,berry,'Pinned bridge')
 a[2].scatter(0,csv('CI5').eV.max(),s=40,color=navy,marker='x',label='2 × 2 × 2 climbing band')
 a[2].set_xticks([-2,0,2]);a[2].margins(x=.18,y=.50);a[2].legend(loc='upper right',fontsize=7.9)
 save(f,'DFT','20_Layer_Spacing')
 done('Strain_Figure',t)
if __name__=='__main__':lattice()
