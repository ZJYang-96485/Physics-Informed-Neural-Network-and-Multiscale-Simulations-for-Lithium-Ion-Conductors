from cases import *
if __name__=='__main__':
 f=L/'Rule_Lock.json'
 q=df('Stencil_Pilot')
 assert len(q)==112
 q['both']=q.strict_16&q.strict_32
 out=q.groupby('rule').agg(n=('id','size'),both=('both','sum'),fields=('field','sum'),worstG=('effective_error','max'),J=('J_L2','max'),prior_error=('old_res_32','max'),max_wall=('wall_excess_32','max'))
 out=out.sort_values(['both','fields','worstG'],ascending=[False,False,True])
 tab('Development',out.reset_index())
 if not f.exists():write(f,dict(rule=str(out.index[0]),time=stamp(),pilot=sha256(D/'Stencil_Pilot.csv'),code=sha256(W/'scripts/stencilw.py'),reserved=sha256(D/'Reserved_Frames.csv')))
 print(out)
