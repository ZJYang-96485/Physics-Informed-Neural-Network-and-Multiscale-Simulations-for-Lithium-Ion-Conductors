"""Purely synthetic tests of the native metric path and paired sensitivity screen."""
import io
from unittest.mock import patch
import csv
import numpy as np
import signals as s
import score as a
import verify_scores as audit

def fails(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('invalid support accepted')

def fake(sparse=False):
    for p in range(1,37):
        x = np.array([-.05,0.,1.,2.,4.,5.])
        v = np.array([2999.,3001.,3002.,3002.,3004.,3004.])
        q = np.array([-.01,0.,.2,.5,.8,1.])
        r = np.array([0.,1.,2.,10.,30.,60.,120.])
        t = (np.array([0.,.1,1.7,2.5,3.9,4.,20.,100.,121.,400.]) if sparse
             else np.r_[0.,np.arange(.1,121.,.63),400.])
        u = 3000.-.04*t
        g = np.union1d(t[(t>=2.)&(t<=120.)],r[r>=2.])
        raw = np.interp(g,t,u)
        event = dict(pulse=p,gap_s=.03,noise_mV=.02,late_mV_per_s=-.04,D_mV=4.72,
                     zero_mV=u[0],two_mV=raw[0],jump_mV=v[-1]-u[0],end_rest_mV=raw[-1])
        data = dict(x=x,q=q,v=v,i=np.full(len(x),1.e-3),r=r,rt=t,rv=u,g=g,Y=raw[0]-raw,raw=raw,event=event)
        pred = {}
        for model in s.METHODS:
            bias = .2 if model=='m37' else 2.
            pred[model] = v+bias,3000.-(.04+bias/118)*r
        pred['RC1_24N'] = None,-.04*(r-2)
        rec = dict(pulse=p,predictions=pred,scenarios={k:{'temperature_lo':pred[k],'temperature_hi':pred[k],'half':pred[k]} for k in ('m37','sphereA','sphereV')},
                   excess={'m37':(v-3000,r*.02)})
        yield rec,data

def test():
    x = np.array([0.,2.])
    e = np.array([1.,-1.])
    assert s.norm(x,e)==(.5,0.)
    assert s.window(x,e,.5,1.5)==(.25,0.)
    assert s.norm(x,np.array([2.,-1.]))==(5./6.,.5)
    fails(lambda:s.norm(x[::-1],e))
    fails(lambda:s.norm(np.array([0.,0.]),e))
    fails(lambda:s.window(x,e,-.01,2.))
    fails(lambda:s.window(x,e,1.,2.01))
    rec,data = next(fake())
    e = s.errors(data,'B',s.prepare(data,rec['predictions']['B']))
    assert abs(e['Q']-2)<1e-12 and abs(e['D']-2)<1e-12 and abs(e['Y']-1)<1e-12
    assert abs(e['jump_bias']-2)<1e-12 and abs(e['D_bias']-2)<1e-12
    assert len(s.measured_scenarios(data))==13
    md = dict(controls=dict(baseline='B',electrical='RC',sphere='sphereA'),candidates=['m37','robin'],
              models={m:dict(coverage=list(range(1,37))) for m in rec['predictions']},
              scenarios={'temperature_lo':'temperature','temperature_hi':'temperature','half':'time'})
    with patch.object(a,'labels',lambda recs,path:fake()):
        result = a.calculate(None,None,md)
    table = lambda name:list(csv.DictReader(io.StringIO(result[name].decode())))
    assert len(table('errors.csv'))==36*8
    def read(path):
        content = result[path.name]
        if path.suffix=='.gz':
            content = a.gzip.decompress(content)
        return list(csv.DictReader(io.StringIO(content.decode())))
    # Exercise the separate table reader against this in-memory fixture.
    with patch.object(audit.Path,'read_bytes',return_value=a.json.dumps(dict(plan=a.LOCK,payload={})).encode()):
        with patch.object(audit,'rows',read):
            audit.verify_tables(a.HERE)
    assert abs(audit.exact([0.,2.],[2.,-1.])[0]-5./6.)<1e-14
    assert all(int(r['clears'])==(r['model']=='m37') for r in table('screen.csv')), table('screen.csv')[:2]
    assert all(abs(float(r['gain'])-1.8)<1e-12 for r in table('guards.csv') if r['metric']=='Q' and r['model']=='m37')
    # Sparse observations can invalidate the favorable result despite unchanged nominal scores.
    with patch.object(a,'labels',lambda recs,path:fake(sparse=True)):
        result = a.calculate(None,None,md)
    assert not all(int(r['clears']) for r in table('screen.csv') if r['model']=='m37')
    print('Sparse stress',table('screen.csv')[:2])
    def subset():
        for rec,data in fake():
            if rec['pulse']==35:
                del rec['predictions']['m37']
            yield rec,data
    md['models']['m37']['coverage'].remove(35)
    with patch.object(a,'labels',lambda recs,path:subset()):
        result = a.calculate(None,None,md)
    assert not any(int(r['clears']) for r in table('screen.csv'))
    print('PASS synthetic support, crossing, crop, polarity, relative levels, complete paired gain and missing case')
if __name__=='__main__':
    test()
