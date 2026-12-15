"""Audit loss of precision in the frozen acquisition before computing any requested targets."""
from core import *
import pandas as pd,numpy as np
from scipy.special import log_ndtr
t=L/'stable_tail_lock.json';u=read(L/'proposals.json');p=D/'proposal_inputs.csv'
assert not t.exists() and sha(p)==u['inputs'] and not any((A/(j['name']+'.json')).exists() for j in u['jobs'])
z=pd.read_csv(p)
assert all(z.old.isin(['negative','positive'])) and (z.change_proxy==0).all()
sign=np.where(z.old=='positive',1,-1)
z['deviates']=(.5*z.budget-sign*z.gp_mu)/z.gp_sd
z['log_change']=log_ndtr(z.deviates)
w=int(z.loc[z.log_change.idxmax(),'seed'])
q=D/'proposal_tail.csv';write(q,z.to_csv(index=False))
save(t,dict(utc=stamp(),source=sha(L/'proposals.json'),code=sha(__file__),output=sha(q),stable_GP=w,smallest=u['smallest'],tie_id=u['GP'],note='Before any active outcome. Every original probability rounded to zero, so argmax selected first ID. Preserve that solve as a diagnostic. Evaluate exactly the same utility using log normal CDF. Count duplicate decisions once. These are extreme uncalibrated tails.'))
print(w,z.deviates.max(),z.log_change.max())

