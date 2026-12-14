from vacancy import *
def main():
 t=timer()
 x=read(F/'CI5.npz')['X_A']
 out=[]
 for i,name in [(0,'site'),(2,'bridge')]:
    data=run('tight_'+name,setup(x[i]).replace('conv_thr=2.0d-8','conv_thr=1.0d-10'),limit=1200)
    z=numbers(data)
    a,b=re.findall(r'Total force\s*=\s*([\d.]+)\s+Total SCF correction\s*=\s*([\d.]+)',data)[-1]
    if i==0:E0=z['energy_eV']
    sn='saddle90' if i else 'site_standard'
    ref=(B/sn/'scf.out').read_text(errors='replace')
    old=numbers(ref)
    out.append(dict(name=name,**z,reference_Fmax=old['fmax'],energy_change_meV=(z['energy_eV']-old['energy_eV'])*1.e3,correction_eV_A=float(b)*13.605693123/.52917721,warning='large: reduce' in data,delta_eV=z['energy_eV']-E0))
    tab('Electronic_Threshold',out)
 done('ForceCheck',t)
if __name__=='__main__':main()
