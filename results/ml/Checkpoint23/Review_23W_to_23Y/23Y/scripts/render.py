from figs import *
from vol import volume
from reversal import reversal
if __name__=='__main__':
 trial='pilot' if 'proof' in sys.argv else 'reserved'
 for f in [cell,experiment,onset,volume,lengths,model_info]:
  guard(2.,30) if sys.platform=='win32' and (X/'runs').exists() and time.time()+60<STOP else None
  f();print(f.__name__,flush=True)
 rank(trial);learning(trial)
 if trial=="reserved":reversal()
 print('rendered',trial)
