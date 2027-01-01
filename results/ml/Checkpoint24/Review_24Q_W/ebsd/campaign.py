"""Deterministic offline replay. All paths are explicit or relative to this file."""
from sources import HERE, Z, require, section_bytes, save, fhash
from texture import reconstruct
from pulse import run
import bridge
import numpy as np
from pathlib import Path
import argparse,io,csv,json,gzip,time
from itertools import product

SETTINGS=dict(base={},half_step=dict(dt=.25),fine=dict(level=2),d05=dict(nz=1),d20=dict(nz=4),d40=dict(nz=8),
              **{k:dict(nz=8,stack=k) for k in ('split','rake+','rake-')})
SIDES=['right','left']
TEXTURES=['ordered','permuted']

def csvbytes(rows):
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()
def pack(rows):
    return gzip.compress(csvbytes(rows),mtime=0)
def guard():
    plan=json.loads((HERE/'plan.json').read_bytes())
    repair=json.loads((HERE/'repair.json').read_bytes())
    require(fhash(HERE/'plan.json')==repair['original_plan'],'original plan')
    plan['sha256'].update(repair['approved_fix_sha256'])
    for name,digest in plan['sha256'].items():
        require(fhash(HERE/name)==digest,'plan mismatch '+name)
def event_errors(ref,got):
    errs=dict(uV=0.,occupancy=0.,flux=0.)
    require(len(ref)==len(got)==6,'pulse event count')
    for a,b in zip(ref,got):
        require(a['time_s']==int(b.get('event',b.get('time_s'))),'event time')
        for k in a:
            if k=='time_s':continue
            q='uV' if k.endswith('uV') else ('occupancy' if k=='mean_occupancy' else 'flux')
            errs[q]=max(errs[q],abs(a[k]-b[k]))
    require(errs['uV']<1e-5 and errs['occupancy']<1e-10 and errs['flux']<1e-8,'event residual')
    return errs
def table_entry(audit,events):
    evt={e['event']:e for e in events}
    volts=lambda k:evt[k]['deltaV_uV']
    return dict(**audit,load_uV=volts('240'),jump_uV=volts('240')-volts('zero'),
                rest2_uV=volts('242')-volts('360'),rest10_uV=volts('250')-volts('360'))
def reference(p,archive,out):
    targets=json.loads(gzip.decompress((HERE/'targets.json.gz').read_bytes()))
    summary={r['case']:r for r in csv.DictReader((HERE/'summary.csv').read_text().splitlines())}
    steady=[]
    z=dict(p,rotations=p['ordered'])
    raw=np.load(io.BytesIO(section_bytes(archive)),allow_pickle=False) if archive else None
    for a in targets['steady_replay']['fields']:
        s,x=bridge.steady(z,**{k:a[k] for k in ['level','beta','mode','ratio']})
        require(s['ndof']==a['ndof'] and max(abs(s[k]-a[k]) for k in ['G','Jy_rms','Jz_rms'])<1e-9,'steady reference')
        row=dict(**s,archived_difference=a['max_archived_field_difference'])
        if raw is not None:
            name='{mode}_{level}_{beta}'.format(**s)
            require(raw[name].shape==x.shape,'field shape')
            absdiff=np.max(abs(raw[name]-x),axis=(0,1,2))
            require(max(absdiff)<1e-9,'steady field')
            row.update(dict(zip(('max_X','max_Jx','max_Jy','max_Jz'),absdiff)))
        steady.append(row)
    save(out/'steady.csv',csvbytes(steady))
    records=[]
    events=[]
    payloads={}
    for a in targets['cases']:
        key,mode=a['case'],a['mode']
        print(key,mode,flush=True)
        kw=dict(mode=mode,**bridge.cases[key])
        b,r=bridge.pulse(z,**kw)
        err=event_errors(a['events'],b['events'])
        for k in ('level','mode','beta','history','ratio','depth_um','dt','D0'):
            require(b[k]==a[k],'setting '+k)
        audit,ev,fields,trace=run(p,trace=True,**kw)
        compare=event_errors(b['events'],[e for e in ev if e['event']!='zero'])
        diff=abs(fields['240']-np.concatenate([r['X'][...,None],r['flux']],axis=-1))
        require(diff[...,0].max()<1e-10 and diff[...,1:].max()<1e-8,'independent field')
        info=table_entry(audit,ev)
        require(abs(info['load_uV']-float(summary[key][mode+'_uV']))<1e-5,'summary')
        records.append(dict(case=key,mode=mode,history=b['history'],**info,
            **{'archive_'+k:v for k,v in err.items()},**{'independent_'+k:v for k,v in compare.items()},
            field_X=diff[...,0].max(),field_J=diff[...,1:].max(),
            **{'bridge_'+k:b[k] for k in ('inventory_abs','kinetic_spread_V','rate_abs_A_m2','linear_abs')}))
        events.extend(dict(case=key,mode=mode,**r) for r in ev)
        if key=='A':
            payloads[mode+'_trace']=trace
            for q in ('240','zero','242','360'):
                # Retain one common slice at the first z center, plus the wet-face array.
                payloads[mode+'_'+q]=fields[q][:,:,0,:]
                payloads[mode+'_'+q+'_j']=fields[q+'_j']
    require(len(set((r['case'],r['mode']) for r in records))==33,'bridge count')
    save(out/'pulses.csv',csvbytes(records))
    save(out/'pulse_events.csv.gz',pack(events))
    null=controls(p)
    save(out/'controls.json',null)
    b=io.BytesIO()
    np.savez_compressed(b,**payloads)
    save(out/'section.npz',b.getvalue())
def controls(p):
    # Homogeneous insulating slab and simultaneous proper rotation of the map and tensor.
    q=np.diag([-1.,-1.,1.])
    rotated=dict(p,grain=p['grain'][::-1,::-1],ordered=q@p['ordered'])
    result={}
    for k,patch,kw in [('isotropic',p,dict(beta=0,ratio=1)),('rigid',rotated,{})]:
        a,e,f,_=run(p,port='right',**kw)
        b,g,h,_=run(patch,port='left',**kw)
        ref=f['240'][::-1,::-1]
        delta=h['240']-np.concatenate([ref[...,0:1],ref[...,1:]@q],axis=-1)
        result[k]=dict(duV=max(abs(x['deltaV_uV']-y['deltaV_uV']) for x,y in zip(e,g)),
            dX=abs(delta[...,0]).max(),dJ=abs(delta[...,1:]).max(),dG=abs(a['G']-b['G']))
        require(max(result[k].values())<1e-7,'rotation invariant')
        if k=='isotropic':
            require(abs(a['G']-1)<1e-10 and abs(ref[...,2:]).max()<1e-9,'slab')
            result[k].update(G=a['G'],transverse=abs(ref[...,2:]).max())
    return result

def mesh_error(coarse,test,setting):
    if setting=='fine':
        a,b,c,n=coarse.shape
        test=test.reshape(a,2,b,2,c,2,n).mean((1,3,5))
    out={}
    for key,col in [('X',0),('Jx',1),('Jy',2),('Jz',3),('J',slice(1,4))]:
        rms=lambda f:np.linalg.norm(f.ravel())/np.sqrt(coarse[...,0].size)
        x,y=coarse[...,col],test[...,col]
        out[key+'_rms']=rms(y)
        out[key+'_error']=rms(x-y)
        out[key+'_rel']=rms(x-y)/max(rms(y),1e-12)
    return out

def contrasts(rows):
    loads={(r['window'],r['history'],r['port'],r['texture'],r['setting']):r['load_uV'] for r in rows}
    table=[]
    for name,hist in product(Z,'AB'):
        val=lambda k,p,t:loads[name,hist,p,t,k]
        allowance={(p,t):abs(val('fine',p,t)-val('base',p,t))+abs(val('half_step',p,t)-val('base',p,t))+.001
                   for p,t in product(SIDES,TEXTURES)}
        er,el=[sum(allowance[p,t] for t in TEXTURES) for p in SIDES]
        for setting in SETTINGS:
            if setting in ('split','rake+','rake-'): continue
            a,b,c,d=[val(setting,p,t) for p,t in product(SIDES,TEXTURES)]
            r,l=a-b,c-d
            table.append(dict(window=name,history=hist,setting=setting,right_uV=r,left_uV=l,
                interaction_uV=l-r,shrinkage_uV=abs(r)-abs(l),ordered_left_minus_right_uV=c-a,
                permuted_left_minus_right_uV=d-b,
                right_allowance_uV=er if setting=='fine' else '',
                left_allowance_uV=el if setting=='fine' else '',
                lower_uV=abs(r)-abs(l)-er-el if setting=='fine' else '',
                upper_uV=abs(r)-abs(l)+er+el if setting=='fine' else ''))
    return table

def extension(patches,out):
    records=[]
    comparisons=[]
    events=[]
    snapshots={}
    for window,hist,port in product(Z,'AB',SIDES):
        print(window,hist,port,flush=True)
        p=patches[window]
        for texture in TEXTURES+['native']:
            context=dict(window=window,history=hist,port=port,texture=texture)
            for setting,kw in SETTINGS.items():
                if texture=='native' and setting!='base':continue
                if setting in ('split','rake+','rake-') and texture!='ordered':continue
                audit,ev,f,trace=run(p,texture,port,hist,trace=True,**kw)
                records.append(dict(**context,setting=setting,**table_entry(audit,ev)))
                events.extend(dict(**context,setting=setting,**r) for r in ev)
                if setting=='base':
                    base=f
                    if hist=='A' and texture!='native':
                        snapshots['_'.join([window,port,texture])]=f['240'][:,:,0,:]
                        snapshots['_'.join([window,port,texture,'trace'])]=trace
                if setting in ['half_step','fine']:
                    for ev in ['240','242']:
                        comparisons.append(dict(**context,setting=setting,event=ev,**mesh_error(base[ev],f[ev],setting)))
                if (window,hist,port,texture)==('balanced','A','right','ordered') and setting in ['d40','rake+','rake-','split']:
                    # Four sparse xy sections through the eight-layer example.
                    snapshots[setting]=f['240'][:,:,[0,3,4,7],:]
                    snapshots[setting+'_trace']=trace
    save(out/'arms.csv.gz',pack(records))
    save(out/'events.csv.gz',pack(events))
    save(out/'mesh.csv.gz',pack(comparisons))
    save(out/'effects.csv',csvbytes(contrasts(records)))
    buf=io.BytesIO()
    np.savez_compressed(buf,**snapshots)
    save(out/'views.npz',buf.getvalue())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,help='local archive repository or 24F 06_Section.npz')
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--part',choices=['reference','extension','all'],default='all')
    args=parser.parse_args()
    guard()
    patches,rows=reconstruct()
    if args.part in ('reference','all'):
        save(args.out/'grains.csv',csvbytes(rows))
        reference(patches['original'],args.archive,args.out)
    if args.part in ('extension','all'):
        extension(patches,args.out)
    print('Completed',args.part)
if __name__=='__main__': main()

