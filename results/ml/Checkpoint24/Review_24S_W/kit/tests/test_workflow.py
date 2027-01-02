"""Test guard behavior and the complete lock/replay protocol in a tiny temporary directory.
Run with TEMP/TMP pointing inside the admitted job tree. Uses mock outputs exclusively.
"""
import sys,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from run_panel import run_series,read,supervise
import report,panel,paired_ml,space_guard,fields,morphology,remap
from verify import check

def fails(fn):
    try:fn()
    except (ValueError,FileNotFoundError):return
    raise ValueError('Unexpected acceptance')

def mock_guard_cli():
    from contextlib import redirect_stdout
    from io import StringIO
    from types import SimpleNamespace
    from unittest.mock import patch
    sg=space_guard
    def call(extra=(),c=12416,d=162944,ac=1,ram=25):
        args=['space_guard','--run',r'D:\S24_mock','--mode','compact',*extra]
        snap=dict(volume_token='test-id',**sg.resources(ac,ram,100))
        result=StringIO()
        with patch.object(sys,'argv',args), patch.object(sg,'os',SimpleNamespace(name='nt')),              patch.object(sg,'tree_mib',return_value=0), patch.object(sg,'system_snapshot',return_value=snap),              patch.object(sg,'free_mib',side_effect={'C':c,'D':d}.__getitem__), redirect_stdout(result):
            rc=sg.main()
        z=json.loads(result.getvalue())
        check((rc==0)==(z['status']=='OK'),'guard exit code')
        return z
    check(call()['volume_token']=='test-id' and call()['status']=='OK','admission token')
    recheck=['--check','--pending-mib','8']
    check(call(recheck+['--token','test-id'])['status']=='OK','recheck')
    for z in [call(recheck),call(recheck+['--token','wrong']),call(ac=0),call(ram=24),
              call(c=10919),call(d=162943)]:
        check(z['status']=='HOLD','guard missed risk')
    check(call(c=10919)['additional_free_MiB']['C']==1497,'wrong deficit')

def main():
    check(__debug__,'Run without -O')
    mock_guard_cli()
    space_guard.self_test();paired_ml.test();fields.self_test();morphology.test();remap.synthetic()
    check(supervise([sys.executable,'-B','-c','print(123)'],lambda:None)==123,'worker control')
    check(supervise([sys.executable,'-B','-c','print(123)'],lambda:None,as_text=True).strip()=='123','worker text')
    def stop():raise ValueError('simulated hold')
    fails(lambda:supervise([sys.executable,'-B','-c','print(100)'],stop))
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)/'mock'
        order=[]
        def synth(argv):
            if '--plan' in argv:return panel.GROUPS
            if '--receipts' in argv:
                return panel.score(folder,argv[-1] if '--expect' in argv else None)
            parent=argv[1];s=int(parent);stage=argv[3];g=panel.cohort(s)
            order.append((parent,stage))
            if stage=='fine' and g!='train':
                check(read(folder,'lock.rcpt')['lock_sha256']==argv[-1],'early release')
            y={'parent':parent,'stage':stage,'cohort':g,'grid_sha':'stub'+parent,
               'seconds':1.25,'kind':'power' if g!='shift' else 'uniform','features':{'d50_um':.36,'d90_um':.65,'c2':.4},'arms':{}}
            for h in 'AB':
                y['arms'][h]={}
                for k,fac in [('coarse',1.),('fine',1.01),('half',1.001)]:
                    w=(1+s%30)*fac*(1 if h=='A' else .4)
                    sample=dict(mV_rise=w/1e3,lag_mol_m3=w,xyz_rms=[0,0,w],top5_A_m2=w)
                    y['arms'][h][k]={'events':{'240':sample}}
                import numpy as np
                x=np.ones((2,2,2,3))
                d=fields.compare(x,x*1.02,np.ones(x.shape[:3]))
                y['arms'][h]['field_errors']={'240':d,'242':d}
            return y
        identity={'mock':True}
        run_series(folder,synth,lambda:None,identity)
        check(len(order)==80 and len(set(order))==80,'incomplete panel')
        s=read(folder,'scores.rcpt')
        check(len(s['predictions'])==64 and len(s['by_cohort'])==2,'scoring')
        run_series(folder,synth,lambda:None,identity)
        check(len(order)==80,'resume duplicated cases')
        tab=report.summarize(folder)
        check(len(tab)==3 and tab['blind']['field_summary']['240']['arms']==16,'Wrong field count')
        json.dumps(tab,allow_nan=False)
        fails(lambda:run_series(folder,synth,lambda:None,{'mock':False}))
        f=folder/(str(panel.GROUPS['train'][0])+'_fine.rcpt')
        f.write_bytes(f.read_bytes()+b' ')
        fails(lambda:run_series(folder,synth,lambda:None,identity))
    print('PASS simulated 80 receipts, withheld predictions, resume, tamper and resource checks.')
if __name__=='__main__':main()
