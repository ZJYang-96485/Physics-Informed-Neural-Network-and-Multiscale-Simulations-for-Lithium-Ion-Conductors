"""Pre-NEB endpoint scalars; source structures only, no target energy/images."""
from itertools import product
import numpy as np
from pymatgen.core import Element
from src.models.checkpoint19_geometry import as_structure,site_descriptors,shortest_image_audit
from src.transport.checkpoint18_descriptors import ANION_PROXY
from src.transport.checkpoint18_geometry import certified_image_search

def generic_anion_shell(structure,mover):
    """Same complete-sixth-shell convention for a verified non-Li/Na cation."""
    s=as_structure(structure)
    if s[mover].specie.symbol in ANION_PROXY:raise ValueError('Anion-mobile cases require a different physical descriptor contract')
    indices=[i for i,x in enumerate(s) if x.specie.symbol in ANION_PROXY]
    if not indices:raise ValueError('No recognized host-anion proxy')
    delta=s.frac_coords[indices]-s.frac_coords[mover];delta-=np.rint(delta)
    lattice=s.lattice.matrix;sigma=np.linalg.svd(lattice,compute_uv=False)[-1]
    if sigma<1e-8:raise ValueError('Singular lattice')
    for radius in range(13):
        images=np.array(list(product(range(-radius,radius+1),repeat=3)),int)
        vectors=((delta[:,None,:]+images[None,:,:])@lattice).reshape(-1,3)
        radii=np.linalg.norm(vectors,axis=1)
        if len(radii)<6:continue
        if np.any(radii<1e-8):raise ValueError('Coincident mover/anion')
        kth=float(np.partition(radii,5)[5])
        if sigma*(radius+.5)>kth+1e-8:return vectors[radii<=kth+1e-8]
    raise ValueError('Complete periodic shell not certified')

def local_endpoint(structure,mover):
    s=as_structure(structure)
    if s[mover].specie.symbol in {'Li','Na'}:
        values,certificate=site_descriptors(s,int(mover))
    else:
        shell=generic_anion_shell(s,mover);r=np.linalg.norm(shell,axis=1);u=shell/r[:,None]
        cosine=np.clip(u@u.T,-1.,1.);p4=(35*cosine**4-30*cosine**2+3)/8
        from src.transport.checkpoint18_descriptors import periodic_voronoi_volumes
        volumes,proof=periodic_voronoi_volumes(s)
        if not proof['certified_complete']:raise ValueError('Uncertified periodic Voronoi partition')
        values=dict(cp19_initial_radial_distortion=float(np.mean(abs(r-r.mean()))/r.mean()),cp19_initial_anion_q4=float(np.sqrt(max(0.,p4.mean()))),cp19_initial_point_voronoi_A3=float(volumes[mover]))
        certificate={'Voronoi':proof}
    distances=s.get_neighbors(s[mover],3.0,include_index=True)
    cn=sum(neighbor.specie.symbol in ANION_PROXY and neighbor.nn_distance<=3.0+1e-8 for neighbor in distances)
    anions=[i for i,x in enumerate(s) if x.specie.symbol in ANION_PROXY]
    cations=[i for i,x in enumerate(s) if x.specie.symbol not in ANION_PROXY and x.specie.symbol!=s[mover].specie.symbol]
    def nearest(indices):
        return min(np.linalg.norm(certified_image_search(s.lattice.matrix,s.frac_coords[i]-s.frac_coords[mover])[0]) for i in indices) if indices else np.nan
    values.update(cn_3A=float(cn),anion_min_A=float(nearest(anions)),cation_min_A=float(nearest(cations)))
    return values,certificate

def directional_geometry(initial,final,mover):
    a=as_structure(initial);b=as_structure(final);audit=shortest_image_audit(a,b,mover)
    if not audit['path_geometry_primary_eligible']:
        return dict(x20_direction_anion_alignment=np.nan,x20_line_anion_clearance_A=np.nan),audit
    vector,_=certified_image_search(a.lattice.matrix,b.frac_coords[mover]-a.frac_coords[mover])
    length=np.linalg.norm(vector)
    if length<=1e-8:raise ValueError('Zero-length geometric path')
    # Certified finite periodic-image search for point-to-segment distances.
    # An incumbent clearance <= distance to any anion at the initial site.
    # An image with smaller clearance must lie within length+incumbent of start.
    anions=[i for i,x in enumerate(a) if x.specie.symbol in ANION_PROXY]
    deltas=a.frac_coords[anions]-a.frac_coords[mover]
    incumbent=min(np.linalg.norm(certified_image_search(a.lattice.matrix,d)[0]) for d in deltas)
    sigma=np.linalg.svd(a.lattice.matrix,compute_uv=False)[-1]
    radius=(length+incumbent+1e-8)/sigma
    candidates=[]
    for delta in deltas:
        low=np.ceil(-delta-radius-1e-12).astype(int);high=np.floor(-delta+radius+1e-12).astype(int)
        images=np.array(list(product(*(range(lo,hi+1) for lo,hi in zip(low,high)))))
        if len(images):candidates.extend((delta+images)@a.lattice.matrix)
    vectors=np.asarray(candidates)
    t=np.clip((vectors@vector)/(length*length),0.,1.)
    clearance=float(np.linalg.norm(vectors-t[:,None]*vector,axis=1).min())
    from src.models.checkpoint19_geometry import complete_anion_shell
    shell=complete_anion_shell(a,mover)[0] if a[mover].specie.symbol in {'Li','Na'} else generic_anion_shell(a,mover)
    alignment=float(np.abs((shell/np.linalg.norm(shell,axis=1)[:,None])@(vector/length)).max())
    audit.update(segment_image_bound_certified=True,segment_image_candidates=len(vectors))
    return dict(x20_direction_anion_alignment=alignment,x20_line_anion_clearance_A=clearance),audit

def endpoint_features(initial,final,mover):
    a,b=as_structure(initial),as_structure(final)
    if a.species!=b.species:raise ValueError('Endpoint identity/order mismatch')
    first,c0=local_endpoint(a,mover);last,c1=local_endpoint(b,mover)
    mapping={'cn_3A':'anion_cn_3A','anion_min_A':'anion_min_A','cation_min_A':'cation_min_A',
      'cp19_initial_radial_distortion':'radial_distortion','cp19_initial_anion_q4':'Q4',
      'cp19_initial_point_voronoi_A3':'voronoi_A3'}
    values={}
    for source,name in mapping.items():
        values['x20_initial_'+name]=first[source];values['x20_final_'+name]=last[source]
        values['x20_delta_'+name]=last[source]-first[source]
    host=[x.specie for x in a if x.specie.symbol!=a[mover].specie.symbol]
    values.update(x20_host_anion_fraction=sum(x.symbol in ANION_PROXY for x in host)/len(host),
       x20_host_TM_fraction=sum(x.is_transition_metal for x in host)/len(host),
       x20_host_polyanion_fraction=sum(x.symbol in {'B','P','Si','S'} for x in host)/len(host))
    directional,audit=directional_geometry(a,b,mover);values.update(directional)
    # Endpoint subtraction creates ~1e-16 signed differences for symmetric sites.
    # These must not become learned path identifiers. Tolerance is independent of y.
    cleaned={name:float(value) for name,value in values.items() if np.isfinite(value) and value!=0 and abs(value)<1e-10}
    for name in cleaned:values[name]=0.
    import json
    audit['numerical_zero_cleanup_original_values']=json.dumps(cleaned,sort_keys=True)
    audit['numerical_zero_absolute_tolerance']=1e-10
    audit.update(initial_voronoi_certified=c0['Voronoi']['certified_complete'],final_voronoi_certified=c1['Voronoi']['certified_complete'])
    return values,audit

def blocks(core):
    return {'CP19_12':list(core),
      'Coordination':list(core)+['x20_initial_anion_cn_3A','x20_delta_anion_cn_3A'],
      'Radial':list(core)+['x20_initial_anion_min_A','x20_delta_anion_min_A','x20_delta_radial_distortion'],
      'Angular':list(core)+['x20_delta_Q4'],
      'Voronoi':list(core)+['x20_delta_voronoi_A3'],
      'Cation':list(core)+['x20_initial_cation_min_A','x20_delta_cation_min_A'],
      'Path_proxy':list(core)+['x20_direction_anion_alignment','x20_line_anion_clearance_A'],
      'Host_chemistry':list(core)+['x20_host_anion_fraction','x20_host_TM_fraction','x20_host_polyanion_fraction'],
      'Endpoint_compact':list(core)+['x20_initial_anion_cn_3A','x20_delta_anion_cn_3A','x20_initial_anion_min_A','x20_delta_anion_min_A','x20_delta_radial_distortion','x20_delta_Q4','x20_delta_voronoi_A3']}
