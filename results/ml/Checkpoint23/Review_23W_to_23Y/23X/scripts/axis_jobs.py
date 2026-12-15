from analyse import *
if __name__=='__main__':
 if sys.argv[1]=='run':
  run('axis',[job(k,n,dt,kind=kind) for k in cases.index for n,dt,kind in [(32,.00125,'bath'),(24,.00125,'bath'),(32,.0025,'bath'),(32,None,'cap')]],2,300)
 z=ledger();q=qualification(z,transitions(z));p=pair_rows(z,q)
 print(p.query("quantity in ['G','peak_sd']")[['group','quantity','gap','movement','decision']])

