"""Independent periodic image and structural geometry, without old audit code."""
import itertools
import numpy as np

def minimum_images(lattice,delta):
    """Complete nearest-image search using a singular-value outside-box bound.

    Start from reduced fractions r in [-1/2,1/2]. Any offset k outside
    [-R,R]^3 has |r+k| >= R+1/2, hence Cartesian length at least
    sigma_min(L)*(R+1/2). Choose R so this exceeds every initial candidate.
    This handles triclinic cells without assuming fractional rounding is exact.
    """
    lattice=np.asarray(lattice,float);delta=np.asarray(delta,float)
    assert lattice.shape==(3,3) and delta.shape[-1]==3 and np.isfinite(delta).all()
    singular=np.linalg.svd(lattice,compute_uv=False);sigma=float(singular[-1])
    if sigma<=1e-10:raise ValueError('Singular/near-singular periodic cell')
    shifts=-np.rint(delta).astype(np.int64);r=delta+shifts
    best=r@lattice;best2=np.sum(best*best,axis=-1);dmax=float(np.sqrt(best2.max()))
    radius=max(0,int(np.ceil(dmax/sigma-.5+1e-12)))
    if (2*radius+1)**3>200000:raise ValueError('Exact search bound exceeds lightweight geometry budget')
    chosen=shifts.copy()
    for shift in itertools.product(range(-radius,radius+1),repeat=3):
        if shift==(0,0,0):continue
        offset=np.asarray(shift,int);v=(r+offset)@lattice;d2=np.sum(v*v,axis=-1)
        update=d2<best2-1e-14
        best=np.where(update[...,None],v,best);chosen=np.where(update[...,None],shifts+offset,chosen)
        best2=np.where(update,d2,best2)
    bound=sigma*(radius+.5)
    assert bound>dmax
    return best,chosen,dict(certified_complete=True,image_offset_radius=radius,
       enumerated_offsets=(2*radius+1)**3,smallest_singular_value_A=sigma,
       initial_max_distance_A=dmax,outside_box_lower_bound_A=bound)

def pair_geometry(structure):
    frac=structure.frac_coords;delta=frac[None,:,:]-frac[:,None,:]
    vectors,shifts,proof=minimum_images(structure.lattice.matrix,delta)
    distances=np.linalg.norm(vectors,axis=-1)
    reference=structure.lattice.get_all_distances(frac,frac)
    error=float(abs(distances-reference).max())
    np.fill_diagonal(distances,np.inf)
    i,j=np.unravel_index(np.argmin(distances),distances.shape)
    return dict(vectors=vectors,distances=distances,shifts=shifts,proof=proof,
       pymatgen_max_abs_difference_A=error,min_pair=(int(i),int(j)),min_distance_A=float(distances[i,j]))

def local_oxygen(structure,mover,pairs,cutoffs=(2.5,3.,3.5)):
    oxygen=np.array([i for i,s in enumerate(structure) if s.specie.symbol=='O'])
    distance=pairs['distances'][mover,oxygen];order=np.argsort(distance,kind='stable');nearest=oxygen[order[:4]]
    radii=pairs['distances'][mover,nearest];unit=pairs['vectors'][mover,nearest]/radii[:,None]
    angles=np.array([np.degrees(np.arccos(np.clip(unit[i]@unit[j],-1,1))) for i in range(4) for j in range(i+1,4)])
    ideal=np.degrees(np.arccos(-1/3));mean=float(radii.mean());sd=float(radii.std(ddof=0))
    result=dict(nearest_O_distance_A=float(distance.min()),four_O_mean_A=mean,four_O_SD_A=sd,
       four_O_CV=sd/mean,quadratic_fractional_radial_distortion=float(np.mean(((radii-mean)/mean)**2)),
       four_O_angle_mean_deg=float(angles.mean()),four_O_angle_SD_deg=float(angles.std()),
       four_O_angle_RMS_from_tetrahedron_deg=float(np.sqrt(np.mean((angles-ideal)**2))),
       four_nearest_O_indices=nearest.tolist(),four_nearest_O_distances_A=radii.tolist(),
       six_O_Li_O_angles_deg=angles.tolist())
    for cutoff in cutoffs:result[f'O_CN_{cutoff:.1f}A']=int(np.sum(distance<=cutoff+1e-10))
    # A ball diameter smaller than sigma_min rules out two images of one atom
    # inside the neighbor ball, so pairwise nearest images suffice here.
    result['one_image_per_atom_inside_max_cutoff_proved']=bool(2*max(cutoffs)<pairs['proof']['smallest_singular_value_A'])
    assert result['one_image_per_atom_inside_max_cutoff_proved']
    return result

def reverse(edge):return (edge[1],edge[0],tuple(-x for x in edge[2]))
def orbit(edge,maps,include_reverse=True):
    i,j,image=edge;result=set()
    for rotation,permutation,translations in maps:
        n=rotation@np.asarray(image,int)+translations[j]-translations[i]
        result.add((int(permutation[i]),int(permutation[j]),tuple(int(x) for x in n)))
    if include_reverse:result|={reverse(e) for e in result.copy()}
    return result

def integer_rank(vectors):
    v=[tuple(int(x) for x in row) for row in vectors if any(row)]
    if not v:return 0
    first=np.array(v[0],dtype=np.int64);second=next((np.array(row,dtype=np.int64) for row in v if np.any(np.cross(first,row))),None)
    if second is None:return 1
    normal=np.cross(first,second)
    return 3 if any(int(normal@np.array(row,dtype=np.int64))!=0 for row in v) else 2

def topology(n_sites,edges):
    from collections import defaultdict,deque
    edges=set(edges);assert all(reverse(e) in edges for e in edges)
    adjacency=defaultdict(list)
    for e in sorted(edges):adjacency[e[0]].append(e)
    seen=set();components=[]
    for root in range(n_sites):
        if root in seen:continue
        positions={root:np.zeros(3,dtype=np.int64)};queue=deque([root]);cycles=set()
        while queue:
            i=queue.popleft()
            for _,j,n in adjacency[i]:
                proposed=positions[i]+np.array(n,dtype=np.int64)
                if j not in positions:positions[j]=proposed;queue.append(j)
                else:cycles.add(tuple(int(x) for x in proposed-positions[j]))
        seen|=set(positions);components.append(dict(sites=sorted(positions),winding_rank=integer_rank(cycles),
            cycle_vectors=[list(v) for v in sorted(cycles) if any(v)]))
    return dict(quotient_component_count=len(components),max_component_dimension=max(c['winding_rank'] for c in components),
        directed_events=len(edges),components=components)
