from decisionsw import *
def check():
 t=timer()
 # Ensure G at the two resolutions belongs to the very same held-out frame and mask.
 res=df('HighTexture').copy();a=theme('HighRes',res)
 q=df('Finer_Transfer');q=q[(q['mode']=='fine')&(q.rule=='spectral')&(q.cohort=='reserved')].set_index('key')
 assert len(q)==len(a)==36
 for i,r in a.iterrows():
    v=q.loc[r.key]
    assert abs(r.fine_G-v.coarse_G)<1.e-9
    for k in ['coarse_G','fine_G','field','scalar','c_L2','J_L2']:a.at[i,k]=v[k]
    a.at[i,'set']='draw'+str(r.seed)
    a.at[i,'rep']=r.seed
 y,z=pair(a)
 tab('High_Reserve_Pairs',y.assign(study='HighTexture'));tab('High_Reserve_Decision',z.assign(study='HighTexture'))
 tab('Reserve_Admission',a[['set','rep','id','ratio','beta','tau','exchange','field','coarse_G','fine_G','J_L2','c_L2','t80_6','sd80_6','peak_sd_6','inventory10_6','inventory80_6','inaccessible_active_6','closed_pores_6','pulse_bound_6','pulse_law_6','pulse_pass_6']])
 done('High_Qualification',t,n=len(a),both=int(z.both_clear.sum()))
if __name__=='__main__':check()
