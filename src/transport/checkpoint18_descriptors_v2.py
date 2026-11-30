"""Versioned, permutation-invariant four-neighbor angular shape proxy.

The original descriptor's arbitrary selection at the fourth-neighbor distance
tie is preserved in v1 and its output column, but excluded from primary inputs.
This implementation averages over every equiprobable four-neighbor subset at
that boundary using exact pair-inclusion probabilities. It is a geometric
proxy, not evidence of tetrahedral coordination or an ionic free-volume model.
"""
import math
import numpy as np
from .checkpoint18_descriptors import configuration_descriptors as descriptors_v1,ANION_PROXY


def tied_four_neighbor_angular_variance(vectors,distance_tolerance_A=1e-7):
    """Expected sum of six squared tetrahedral-angle deviations divided by5.

    All neighbors strictly closer than d4-tol are mandatory. Select the remaining
    slots uniformly without replacement from neighbors within abs(d-d4)<=tol.
    Mandatory pairs have weight1, mandatory/tie pairs k/g, and tie/tie pairs
    k(k-1)/(g(g-1)). No arbitrary Cartesian direction or atom index breaks ties.
    The tolerance handles representation roundoff, not a physical shell width.
    """
    vectors=np.asarray(vectors,float)
    if vectors.ndim!=2 or vectors.shape[1]!=3 or not np.isfinite(vectors).all():
        raise ValueError('Finite neighboring-anion vectors required')
    if len(vectors)<4:return np.nan,dict(status='fewer_than_four_neighbors',tie_group_count=0)
    if not np.isfinite(distance_tolerance_A) or distance_tolerance_A<0:
        raise ValueError('Nonnegative finite distance-tie tolerance required')
    distances=np.linalg.norm(vectors,axis=1)
    if np.any(distances<=0):raise ValueError('Zero-length neighboring-anion vector')
    boundary=float(np.partition(distances,3)[3])
    mandatory=distances<boundary-distance_tolerance_A
    tied=np.abs(distances-boundary)<=distance_tolerance_A
    n_mandatory=int(mandatory.sum());g=int(tied.sum());k=4-n_mandatory
    if n_mandatory>3 or g<k:raise ValueError('Inconsistent nearest-four tie partition')
    chosen=np.flatnonzero(mandatory|tied);units=vectors[chosen]/distances[chosen,None]
    ideal=float(np.degrees(np.arccos(-1/3)));terms=[];weight_sum=[]
    for a in range(len(chosen)):
        for b in range(a+1,len(chosen)):
            ia,ib=chosen[a],chosen[b]
            if mandatory[ia] and mandatory[ib]:weight=1.
            elif mandatory[ia] or mandatory[ib]:weight=k/g
            else:weight=k*(k-1)/(g*(g-1)) if g>1 else 0.
            # atan2 is well conditioned near parallel/antiparallel bonds;
            # arccos amplifies roundoff at cos(theta)=+/-1.
            angle=float(np.degrees(np.arctan2(np.linalg.norm(np.cross(units[a],units[b])),units[a]@units[b])))
            terms.append(weight*(angle-ideal)**2);weight_sum.append(weight)
    if not np.isclose(math.fsum(weight_sum),6.,rtol=0,atol=1e-10):
        raise AssertionError('Expected four-neighbor pair count must be6')
    return math.fsum(terms)/5,dict(status='tie_averaged' if g>k else 'unique_four_neighbor_set',
        mandatory_neighbors=n_mandatory,tie_group_count=g,selected_tie_neighbors=k,
        equivalent_four_neighbor_subsets=math.comb(g,k),distance_tolerance_A=distance_tolerance_A)


def configuration_descriptors(structure,mobile='Li',include_voronoi=False):
    values,voronoi=descriptors_v1(structure,mobile,include_voronoi)
    symbols=np.array([s.specie.symbol for s in structure]);mobile_indices=np.flatnonzero(symbols==mobile)
    anions=np.flatnonzero(np.isin(symbols,list(ANION_PROXY)))
    source,target,image,_=structure.get_neighbor_list(4.5,numerical_tol=1e-8,exclude_self=True)
    vectors=(structure.frac_coords[target]+image-structure.frac_coords[source])@structure.lattice.matrix
    angular=[];ties=0
    for i in mobile_indices:
        selected=(source==i)&np.isin(target,anions)
        shape,metadata=tied_four_neighbor_angular_variance(vectors[selected])
        angular.append(shape);ties+=int(metadata['status']=='tie_averaged')
    values['f_four_nearest_anion_tie_averaged_angle_variance_deg2_mean']=(
        float(np.nanmean(angular)) if np.any(np.isfinite(angular)) else np.nan)
    # Mechanistic/audit metadata is deliberately outside the f_ predictor block.
    voronoi=dict(voronoi,shape_descriptor_version='CP18_tie_averaged_v2',
        mobile_sites_with_fourth_neighbor_tie=ties,angular_tie_tolerance_A=1e-7)
    return values,voronoi
