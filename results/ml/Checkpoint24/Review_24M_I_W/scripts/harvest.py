"""Extract forcing and metadata only. Never request the voltage column."""
import sys,json,hashlib,csv,math
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
F=96485.33212
def num(v):return format(v,'.12g')
def main(cache,base,out):
 r=json.loads((cache/'A.json').read_text('utf8'));assert r['metadata']['version']=='1.0.0'
 file=cache/'charge.parquet'
 content=file.read_bytes()
 meta=next(a for a in r['files']if a['key'].endswith('2327).parquet'))
 assert len(content)==meta['size'] and 'md5:'+hashlib.md5(content).hexdigest()==meta['checksum']
 digest=hashlib.sha256(content).hexdigest()
 assert digest=='8692c4acc8cd7235ae3138f85622356866cddaa85bd352e9b10fc747444ad190'
 f=pq.ParquetFile(file)
 cols=['indices','timepoints [s]','currents [A]','T [°C]','Command']
 data=f.read(columns=cols).to_pandas()
 data.columns=['group','t','I','T_C','cmd']
 assert np.isfinite(data.iloc[:,:4]).all().all() and (np.diff(data.t)>0).all()
 assert (data.I[data.cmd!='Charge']==0).all()
 # Independent interpretation of parameter file C. This is a conditional disk, never an assigned volume.
 thickness=74e-6;phi=.92*(1-.23);S=np.pi*.009**2;V=S*thickness*phi
 cp=3600*52.6/(F*thickness*phi)
 z=[];history=[];proposals=[];sample=[];no=0
 G=data.groupby('group');chron=sorted(G.groups)
 for group in chron:
  part=G.get_group(group)
  if part.cmd.iloc[0]!='Charge':continue
  assert group+1 in chron and G.get_group(group+1).cmd.eq('Pause').all()
  # Each documented charge starts with one opposite-sign transient. Split at reversal.
  assert part.I.iloc[0]>0 and (part.I.iloc[1:]<0).all()
  no+=1;key=f'GITT{no:04d}';rest=G.get_group(group+1)
  v=pd.concat([part.iloc[1:],rest])
  origin=v.t.iloc[0];t=v.t.to_numpy()-origin;dt=np.diff(t)
  current=-v.I.to_numpy()
  av=.5*(current[1:]+current[:-1])
  q=np.r_[0.,np.cumsum(av*dt/3600)]
  h=hashlib.sha256(b't0_s,t1_s,I_A\n')
  for a,b,c in zip(t,t[1:],av):h.update((','.join(map(num,(a,b,c)))+'\n').encode('ascii'))
  hval=h.hexdigest()
  stop=rest.t.iloc[0]-origin
  T=v.T_C.to_numpy()
  def first(mask):
   ids=np.flatnonzero(mask)
   return t[ids[0]] if len(ids) else None
  history.append(dict(id=key,command_id=group,rest_id=group+1,clock_start_s=origin,start_command_s=part.t.iloc[0],pre_transient_A=part.I.iloc[0],pre_transient_dt_s=origin-part.t.iloc[0],prior_s=origin-data.t.iloc[0],duration_s=t[-1],first_zero_s=stop,rest_s=t[-1]-stop,nt=len(v),max_step_s=dt.max(),min_step_s=dt.min(),I_peak_A=current.max(),I_min_extraction_A=current[current>0].min(),charge_Ah=q[-1],charge_left_Ah=current[:-1]@dt/3600,charge_right_Ah=current[1:]@dt/3600,temperature_min_C=T.min(),temperature_max_C=T.max(),source_sha256=digest,drive_sha256=hval))
  for delay in [2,10,30,60,120]:
   tr=rest.t.to_numpy()-rest.t.iloc[0]
   ix=np.argmin(abs(tr-delay))
   sample.append(dict(id=key,requested_delay_s=delay,nearest_record_s=tr[ix],offset_s=tr[ix]-delay,within_horizon=stop+tr[ix]<=900,voltage_read=False))
  for arm in ['FB','FO','RB','RO']:
   p=json.loads((base/'particles'/('D48'+arm)/'particle.json').read_text())
   area=(p['A_ext_m2']+p['A_slot_wet_m2'])/p['V_m3']
   limit=area*p['j_range_A_m2'][1]
   cap=F*(.7949617296261753*63104-p['cbar_range_mol_m3'][0])/3600
   z.append(dict(target=key,arm=arm,status='excluded',first_block='unassigned chemistry, initial lithium, equilibrium and disk at origin',first_block_s=0.,T_proxy_margin_K=-np.max(abs(T-25)),T_proxy_first_s=first(abs(T-25)>1e-9),dt_margin_s=10-dt.max(),horizon_margin_s=900-t[-1],first_over900_s=first(t>900),proxy_V_m3=V,proxy_cmax_mol_m3=cp,proxy_cmax_minus_model=cp-63104,needI_m3=current.max()/limit,needQ_m3=q[-1]/cap,uniform_j_A_m2=current.max()/area/V,proxy_I_margin_A=V*limit-current.max(),first_proxy_I_s=first(current>limit*V),proxy_Q_margin_Ah=V*cap-q[-1],first_proxy_Q_s=first(q>V*cap),prior_negative_extraction_A=-part.I.iloc[0],prehistory_valid='unknown',independent_specimen='unverified',depth_basis='uniform conditional only'))
  if no==1:
   item=dict(case_id=key,source_sha256=digest,specimen_id='2327',segment_id=key,source_version='15537295-v1.0.0',observable='cathode_vs_Li',branch='charge',current_basis='electrode_A',T_basis='measured_sensor_C',solid_volume_m3='unknown',stoich_start='unknown',preparation='unverified',material_id='MJ1_unassigned',t_start_s='0',t_end_s=num(t[-1]),drive_sha256=hval)
   proposals.append(dict(condition=item,proposed_tier='excluded',reason='No registered equilibrium, thermal match or confirmed loading. Full rest exceeds 900 s. 2327 is a record ID only.'))
 assert no==36
 out.mkdir(exist_ok=True,parents=True)
 for k,rows in [('GITT_support',z),('GITT_history',history),('GITT_delays',sample)]:pd.DataFrame(rows).to_csv(out/(k+'.csv'),index=False,lineterminator='\n')
 (out/'proposals.json').write_text(json.dumps(proposals,indent=1)+'\n',encoding='utf8',newline='\n')
 print(len(data),no,'volume',V,'cmax',cp)
 print(pd.DataFrame(history)[['duration_s','first_zero_s','rest_s','max_step_s','I_peak_A','temperature_min_C','temperature_max_C']].agg(['min','max']).to_string())
 print(pd.DataFrame(z).groupby('arm').agg({'proxy_I_margin_A':'min','proxy_Q_margin_Ah':'min','first_proxy_Q_s':'count'}))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
