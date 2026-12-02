"""Certified periodic, target-independent migration-edge geometry.

Adaptation of LiTraj/ions Voronoi ideas, not a literal reproduction of its
four-position source featurizer. Initial/final/midpoint are explicit here.
No energy, force, transition-state or inferred oxidation state is accepted.
"""
from pathlib import Path
from itertools import product,combinations
import sys,math
import numpy as np
from scipy.spatial import HalfspaceIntersection,ConvexHull,QhullError
from scipy.spatial.distance import pdist,squareform
from scipy.sparse.csgraph import minimum_spanning_tree
from pymatgen.core import Structure,Lattice,Element
from ase.data import covalent_radii
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT))
from src.transport.checkpoint18_geometry import certified_image_search
ANIONS={'O','F','S','Se','Te','Cl','Br','I','N'}
TOL=1e-8

def as_structure(raw):
    if isinstance(raw,Structure):return raw.copy()
    if 'sites' in raw:return Structure.from_dict(raw)
    if any(x in raw for x in ['energy','target','migration_barrier_eV','forces','highest_energy_image_index']):raise ValueError('Target data prohibited in geometric input')
    return Structure(raw['lattice_mat'],raw['elements'],raw['coords'],coords_are_cartesian=bool(raw.get('cartesian',False)))

def periodic_cloud(cell,host_cart,host_numbers,query_cart,radius,include_probe=False,probe_Z=3,max_candidates=2000000):
    """All periodic point images within a sphere, with a singular-value bound."""
    cell=np.asarray(cell,float);reduced=Lattice(cell).get_lll_reduced_lattice().matrix;inverse=np.linalg.inv(reduced)
    frac=(np.asarray(host_cart)-query_cart)@inverse;frac-=np.rint(frac) # enumeration origin only; never used as a MIC answer
    labels=np.asarray(host_numbers,int);base_ids=np.arange(len(labels))
    if include_probe:frac=np.vstack([frac,[0,0,0]]);labels=np.r_[labels,int(probe_Z)];base_ids=np.r_[base_ids,-1]
    sigma=float(np.linalg.svd(reduced,compute_uv=False)[-1]);shell=max(1,int(np.ceil(radius/sigma+.5)))
    if len(frac)*(2*shell+1)**3>max_candidates:raise ValueError('Explicit periodic-image candidate budget exceeded')
    images=np.array(list(product(range(-shell,shell+1),repeat=3)),int)
    vectors=((frac[:,None,:]+images[None,:,:])@reduced).reshape(-1,3);distances=np.linalg.norm(vectors,axis=1)
    all_labels=np.repeat(labels,len(images));all_ids=np.repeat(base_ids,len(images));selected=(distances<=radius+TOL)&(distances>TOL)
    if np.any((distances<=TOL)&(all_ids!=-1)):raise ValueError('Probe coincides with a nonmoving host atom')
    assert sigma*(shell+.5)>radius
    return vectors[selected],all_labels[selected],all_ids[selected],dict(certified_sphere_complete=True,singular_value_A=sigma,image_shell=shell,candidate_images=len(vectors),sphere_radius_A=radius)

def polygon_face(vertices,normal):
    normal=normal/np.linalg.norm(normal);axis=np.eye(3)[np.argmin(abs(normal))];u=np.cross(normal,axis);u/=np.linalg.norm(u);v=np.cross(normal,u)
    center=vertices.mean(axis=0);uv=np.c_[(vertices-center)@u,(vertices-center)@v];hull=ConvexHull(uv);ordered=vertices[hull.vertices];area=float(hull.volume)
    angle=0.
    for i in range(1,len(ordered)-1):
        a,b,c=ordered[0],ordered[i],ordered[i+1];ra,rb,rc=map(np.linalg.norm,[a,b,c]);numerator=abs(np.dot(a,np.cross(b,c)))
        denominator=ra*rb*rc+np.dot(a,b)*rc+np.dot(a,c)*rb+np.dot(b,c)*ra
        angle+=2*np.arctan2(numerator,denominator)
    return area,float(angle)

def point_voronoi(cell,host_cart,host_numbers,query_cart,probe_Z=3):
    """Origin Voronoi cell from r·x≤|r|²/2, with omitted-image certificate.

    A point at distance >2R cannot cut a cell whose farthest vertex radius isR.
    The enumerated sphere contains every periodic site up to its radius.
    """
    for radius in [4.,6.,9.,13.5,20.25,30.375]:
        vec,z,ids,proof=periodic_cloud(cell,host_cart,host_numbers,query_cart,radius,True,probe_Z)
        if len(vec)<4:continue
        half=np.c_[vec,-np.einsum('ij,ij->i',vec,vec)/2]
        try:
            intersection=HalfspaceIntersection(half,np.zeros(3));vertices=intersection.intersections;hull=ConvexHull(vertices)
        except QhullError:continue
        maximum=float(np.linalg.norm(vertices,axis=1).max())
        if radius<=2*maximum+1e-7:continue
        faces=[]
        for index,r in enumerate(vec):
            distance=np.linalg.norm(r);mask=abs(vertices@r-distance**2/2)<=1e-7*max(1.,distance**2)
            if mask.sum()<3:continue
            try:area,solid=polygon_face(vertices[mask],r)
            except QhullError:continue
            if area>1e-10:faces.append(dict(index=index,Z=int(z[index]),host_index=int(ids[index]),distance_A=float(distance),area_A2=area,solid_angle=solid))
        proof.update(certified_voronoi_complete=True,maximum_vertex_radius_A=maximum,omitted_images_cannot_cut=radius>2*maximum,
          solid_angle_sum=float(sum(x['solid_angle'] for x in faces)),point_volume_A3=float(hull.volume),cell_surface_A2=float(hull.area),definition='periodic point Voronoi; not ionic free volume')
        if not np.isclose(proof['solid_angle_sum'],4*np.pi,atol=1e-5):raise ValueError('Voronoi solid-angle closure failed')
        return float(hull.volume),faces,proof
    raise ValueError('Point Voronoi completeness not certified within bounded radii')

def complete_shell(cell,host_cart,host_numbers,query,k=12,anion_only=True):
    for radius in [4.,6.,9.,13.5,20.25]:
        vectors,z,ids,proof=periodic_cloud(cell,host_cart,host_numbers,query,radius)
        if anion_only:select=np.array([Element.from_Z(int(q)).symbol in ANIONS for q in z]);vectors,z,ids=vectors[select],z[select],ids[select]
        radii=np.linalg.norm(vectors,axis=1)
        if len(radii)<k:continue
        threshold=float(np.partition(radii,k-1)[k-1]);mask=radii<=threshold+TOL
        return vectors[mask],z[mask],ids[mask],proof
    raise ValueError('Complete local neighbor shell unavailable under explicit anion-proxy convention')

def rips_summaries(points,max_points=24):
    """Exact finite Vietoris–Rips H0/H1 over F2 through triangles.

    Distances are Euclidean within a certified local periodic point cloud.
    This describes local connectivity, not a global diffusion channel.
    """
    points=np.asarray(points,float)
    if not 3<=len(points)<=max_points:raise ValueError('Topology point budget outside3..24; do not arbitrarily truncate tied shells')
    distances=squareform(pdist(points));n=len(points);simplices=[(0.,0,(i,)) for i in range(n)]
    simplices += [(float(distances[i,j]),1,(i,j)) for i,j in combinations(range(n),2)]
    simplices += [(float(max(distances[i,j],distances[i,k],distances[j,k])),2,(i,j,k)) for i,j,k in combinations(range(n),3)]
    simplices.sort(key=lambda x:(x[0],x[1],x[2]));lookup={s[2]:i for i,s in enumerate(simplices)};reduced={};births=set();deaths={};h1=[]
    for col,(time,dimension,simplex) in enumerate(simplices):
        boundary=0
        if dimension:
            for subset in combinations(simplex,dimension):boundary^=1<<lookup[subset]
        while boundary:
            pivot=boundary.bit_length()-1
            if pivot not in reduced:break
            boundary^=reduced[pivot]
        if boundary:
            pivot=boundary.bit_length()-1;reduced[pivot]=boundary;deaths[pivot]=time
            if simplices[pivot][1]==1 and time-simplices[pivot][0]>1e-10:h1.append(time-simplices[pivot][0])
        else:births.add(col)
    h0=np.array([deaths[i] for i in births if simplices[i][1]==0 and i in deaths]);h1=np.array(h1)
    infinite_h1=sum(simplices[i][1]==1 and i not in deaths for i in births)
    return dict(H0_death_max_A=float(h0.max()) if len(h0) else 0.,H0_death_mean_A=float(h0.mean()) if len(h0) else 0.,H0_death_sum_A=float(h0.sum()),
      H1_positive_intervals=float(len(h1)),H1_persistence_max_A=float(h1.max()) if len(h1) else 0.,H1_persistence_sum_A=float(h1.sum()),H1_infinite_intervals=float(infinite_h1))

def property_values(numbers,name):
    result=[]
    for z in numbers:
        e=Element.from_Z(int(z))
        if name=='Z':v=z
        elif name=='covalent_radius_A':v=covalent_radii[int(z)]
        elif name=='electronegativity':v=e.X
        elif name=='ionization_eV':v=e.ionization_energies[0] if e.ionization_energies else None
        result.append(np.nan if v is None else float(v))
    return np.array(result)

def site_features(structure,mover,query_cart,topology=True):
    host=[i for i in range(len(structure)) if i!=mover];coords=structure.cart_coords[host];numbers=np.array([structure[i].specie.Z for i in host]);cell=structure.lattice.matrix
    volume,faces,proof=point_voronoi(cell,coords,numbers,np.asarray(query_cart),structure[mover].specie.Z)
    z=np.array([f['Z'] for f in faces]);areas=np.array([f['area_A2'] for f in faces]);solid=np.array([f['solid_angle'] for f in faces]);radii=np.array([f['distance_A'] for f in faces]);w=solid/solid.max();norm=solid/solid.sum()
    values=dict(voronoi_A3=volume,face_count=float(len(faces)),face_area_mean_A2=float(areas.mean()),face_area_max_A2=float(areas.max()),
      face_effective_CN=float(areas.sum()**2/(areas@areas)),face_distance_min_A=float(radii.min()/2),nearest_neighbor_A=float(radii.min()),
      covalent_clearance_A=float(np.min(radii-property_values(z,'covalent_radius_A')-covalent_radii[structure[mover].specie.Z])))
    for name in ['Z','covalent_radius_A','electronegativity','ionization_eV']:
        prop=property_values(z,name);valid=np.isfinite(prop)
        if valid.all():
            mean=float(norm@prop);values.update({name+'_mean':float(prop.mean()),name+'_std':float(prop.std()),name+'_min':float(prop.min()),name+'_max':float(prop.max()),
              name+'_solid_angle_mean':mean,name+'_solid_angle_std':float(np.sqrt(norm@((prop-mean)**2))),name+'_published_weighted_product_mean':float(np.mean(w*prop))})
        else:
            for suffix in ['mean','std','min','max','solid_angle_mean','solid_angle_std','published_weighted_product_mean']:values[name+'_'+suffix]=np.nan
    allvec,allz,_,_=periodic_cloud(cell,coords,numbers,np.asarray(query_cart),4.)
    distance=np.linalg.norm(allvec,axis=1);is_anion=np.array([Element.from_Z(int(z)).symbol in ANIONS for z in allz]);is_framework=(allz!=structure[mover].specie.Z)&~is_anion
    for cutoff,label in [(2.5,'2p5'),(3.,'3p0'),(3.5,'3p5')]:
        values['anion_proxy_CN_'+label]=float(sum(is_anion&(distance<=cutoff+TOL)));values['framework_cation_CN_'+label]=float(sum(is_framework&(distance<=cutoff+TOL)))
    try:
        vectors,_,_,_=complete_shell(cell,coords,numbers,np.asarray(query_cart),12,True);r=np.linalg.norm(vectors,axis=1);r6=float(np.partition(r,5)[5]);first=r[r<=r6+TOL];second=r[r>r6+TOL]
        u=vectors/r[:,None];cos=np.clip(u@u.T,-1,1);p4=(35*cos**4-30*cos*cos+3)/8
        values.update(anion_min_A=float(r.min()),first_shell_radius_mean_A=float(first.mean()),first_shell_radius_std_A=float(first.std()),
          second_shell_radius_mean_A=float(second.mean()) if len(second) else np.nan,radial_distortion=float(np.mean(abs(first-first.mean()))/first.mean()),Q4=float(np.sqrt(max(0.,p4.mean()))))
        if topology:
            try:values.update(rips_summaries(vectors))
            except ValueError as error:proof['topology_unavailable']=str(error)
    except ValueError as error:proof['anion_shell_unavailable']=str(error)
    return values,proof

def segment_clearance(structure,mover,vector):
    a=structure.cart_coords[mover];host=[i for i in range(len(structure)) if i!=mover];coords=structure.cart_coords[host];numbers=np.array([structure[i].specie.Z for i in host]);length=float(np.linalg.norm(vector))
    if length<TOL:raise ValueError('Zero-length specified edge')
    incumbent=min(np.linalg.norm(certified_image_search(structure.lattice.matrix,(r-a)@np.linalg.inv(structure.lattice.matrix))[0]) for r in coords)
    vec,z,_,proof=periodic_cloud(structure.lattice.matrix,coords,numbers,a,length+incumbent+TOL)
    t=np.clip(vec@vector/(length*length),0,1);distance=np.linalg.norm(vec-t[:,None]*vector,axis=1)
    return dict(segment_clearance_all_A=float(distance.min()),segment_covalent_clearance_A=float(np.min(distance-property_values(z,'covalent_radius_A')))),proof

def edge_features(initial,final,mover,specified_vector=None):
    a,b=as_structure(initial),as_structure(final)
    if a.species!=b.species or isinstance(mover,bool) or not isinstance(mover,int) or not 0<=mover<len(a):raise ValueError('Verified atom correspondence/mover required')
    own=a[mover].specie.symbol;values={};proof={};missing={}
    samecell=bool(np.allclose(a.lattice.matrix,b.lattice.matrix,atol=1e-8,rtol=0));delta=b.frac_coords[mover]-a.frac_coords[mover];mic,offset=certified_image_search(a.lattice.matrix,delta)
    if specified_vector is not None:
        vector=np.asarray(specified_vector,float)
        closure,_=certified_image_search(a.lattice.matrix,(vector-(b.cart_coords[mover]-a.cart_coords[mover]))@np.linalg.inv(a.lattice.matrix))
        if np.linalg.norm(closure)>1e-5:raise ValueError('Specified edge is not periodically equivalent to endpoints')
        direction_known=samecell
    else:
        from src.models.checkpoint19_geometry import shortest_image_audit
        direction=shortest_image_audit(a,b,mover);proof['image_choice']=direction;vector=mic;direction_known=direction['path_geometry_primary_eligible']
    values.update(edge_length_A=float(np.linalg.norm(vector)),MIC_length_A=float(np.linalg.norm(mic)),mobile_is_Na=float(own=='Na'),volume_per_atom_A3=a.volume/len(a))
    for label,structure,query in [('initial',a,a.cart_coords[mover]),('final',b,b.cart_coords[mover])]+([('midpoint',a,a.cart_coords[mover]+vector/2)] if direction_known else []):
        try:
            local,certificate=site_features(structure,mover,query);values.update({'e21_'+label+'_'+k:v for k,v in local.items()});proof[label]=certificate
        except (ValueError,QhullError) as error:missing[label]=str(error)
    if not direction_known:missing['midpoint']='No justified common cell/unambiguous or explicitly supplied image'
    v=[values.get('e21_'+x+'_voronoi_A3',np.nan) for x in ['initial','final','midpoint']]
    if np.isfinite(v).all():
        values.update(voro_min3_A3=min(v),voro_max3_A3=max(v),voro_mean3_A3=float(np.mean(v)),voro_final_minus_initial_A3=v[1]-v[0],
          voro_mid_to_endpoint_mean=v[2]/np.mean(v[:2]),voro_relative_endpoint_asymmetry=abs(v[1]-v[0])/np.mean(v[:2]))
    if direction_known:
        try:segment,certificate=segment_clearance(a,mover,vector);values.update(segment);proof['segment']=certificate
        except ValueError as error:missing['segment']=str(error)
    for key in ['anion_min_A','anion_proxy_CN_3p0','radial_distortion','Q4','face_effective_CN']:
        i,f='e21_initial_'+key,'e21_final_'+key
        if i in values and f in values:values['delta_'+key]=values[f]-values[i]
    host=[x.specie for x in a if x.specie.symbol!=own];counts=Counter(x.symbol for x in host) if host else {}
    fraction=np.array(list(counts.values()),float)/len(host) if host else np.array([])
    values.update(host_element_count=float(len(counts)),host_compositional_entropy=float(-np.sum(fraction*np.log(fraction))) if len(fraction) else np.nan,
      host_anion_proxy_fraction=sum(x.symbol in ANIONS for x in host)/len(host) if host else np.nan)
    for key,val in values.items():
        if np.isfinite(val) and abs(val)<1e-9:values[key]=0.
    return values,dict(certificates=proof,missing_reasons=missing,direction_known=direction_known,actual_target_images_used=False,definition='certified point/edge geometry; not a true transition-state or free-energy barrier')

from collections import Counter
