from campaign import *
def extra(tag):
 keys=[r['case'] for r in csv.DictReader((D/'cases.csv').open())];pick=lambda s:[k for k in keys if k[0] in s]
 if tag=='finepilot':return [job('R00_9430',48,.00125,full=True)]
 if tag=='finer':return [job(k,48,.00125,full=True) for k in pick('NFR')]
 if tag=='halve':return [job(k,48,.000625,full=True) for k in pick('NFR')]
 if tag=='half32':return [job(k,32,.000625) for k in pick('NFR')]
 if tag=='sensitivity':return [job(k,n,dt,beta=b) for b in [.02,.18] for k in pick('N') for n,dt in [(32,.00125),(24,.00125),(32,.0025)]]
 if tag=='betadrive':return [job(k,32,beta=b,kind='cap') for b in [.02,.18] for k in pick('N')]
 raise ValueError(tag)
if __name__=='__main__':run(sys.argv[1],extra(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))

