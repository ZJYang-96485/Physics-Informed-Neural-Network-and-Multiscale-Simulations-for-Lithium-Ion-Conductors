from campaign import *
def suite(tag):
 keys=[r['case'] for r in csv.DictReader((D/'cases.csv').open())];subset=[k for k in keys if k.startswith(('F','N','R00'))]
 if tag=='mesh48':
  return [job(k,48,.00125,full=True) for k in subset if k!='R00_9430']
 if tag=='dt48':
  return [job(k,48,.000625,full=True) for k in subset]
 if tag=='dt32':
  return [job(k,32,.000625) for k in subset if not k.startswith('R00')]
 if tag=='coarse':
  return [job(k,16,.00125) for k in keys if k[0]!='C' and not k.startswith('R00')]
 if tag=='reference24':
  return [job(k,24,.0025) for k in keys if k[0]!='C']
 if tag=='materials':
  return [job(k,n,dt,beta=b) for b in [.02,.18] for k in keys if k[0] in 'NF' for n,dt in [(32,.00125),(24,.00125),(32,.0025)]]
 if tag=='driven':
  return [job(k,32,beta=b,kind='cap') for b in [.02,.18] for k in keys if k[0] in 'NF']
 raise ValueError(tag)
if __name__=='__main__':run(sys.argv[1],suite(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))

