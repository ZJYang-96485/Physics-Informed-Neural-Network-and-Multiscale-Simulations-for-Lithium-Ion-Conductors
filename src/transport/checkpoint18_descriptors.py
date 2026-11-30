"""Target-independent features of a specified DFT-relaxed configuration.

An element-based anion proxy is explicit; no oxidation state is invented.
Periodic neighbor images are counted individually. Empty migration sites are
not invented from occupied-atom geometry. Voronoi volumes are point-atom cells,
not ionic free volumes or transport-accessible volumes.
"""
from itertools import product
import numpy as np
from scipy.spatial import Voronoi, ConvexHull
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ANION_PROXY = {'O','F','S','Se','Te','Cl','Br','I','N'}


def periodic_voronoi_volumes(structure, max_shell=3, volume_rtol=1e-7):
    """Periodic point Voronoi cells with a completeness certificate.

    Work in an equivalent LLL-reduced basis. For any omitted image, at least
    one fractional coordinate lies beyond the enumerated shell. The minimum
    Cartesian distance is bounded by sigma_min(A) times that coordinate gap.
    If this exceeds every central-cell Voronoi vertex radius, no omitted point
    can cut any central Voronoi cell. A volume-partition check is also required.
    """
    reduced = structure.get_reduced_structure(reduction_algo='LLL')
    lattice = reduced.lattice.matrix; frac = np.mod(reduced.frac_coords,1.)
    N = len(frac); sigma = np.linalg.svd(lattice,compute_uv=False)[-1]
    for shell in range(1,max_shell+1):
        images = list(product(range(-shell,shell+1),repeat=3))
        points = np.concatenate([(frac+np.array(image))@lattice for image in images])
        vor = Voronoi(points)
        middle = images.index((0,0,0))*N
        volumes=[]; all_vertices=[]; max_radius=0.; bounded=True
        for i in range(N):
            region=vor.regions[vor.point_region[middle+i]]
            if not region or -1 in region:
                bounded=False;break
            vertices=vor.vertices[region]
            volumes.append(ConvexHull(vertices).volume);all_vertices.extend(vertices)
            max_radius=max(max_radius,float(np.linalg.norm(vertices-points[middle+i],axis=1).max()))
        if not bounded:continue
        vertex_frac=np.array(all_vertices)@np.linalg.inv(lattice)
        coordinate_gap=min(float(shell+1-vertex_frac.max()),float(shell+vertex_frac.min()))
        omitted_distance_bound=sigma*coordinate_gap
        partition_error=abs(sum(volumes)-structure.volume)/structure.volume
        if omitted_distance_bound>max_radius+1e-8 and partition_error<volume_rtol:
            return np.array(volumes),dict(image_shell=shell,
                volume_partition_relative_error=float(partition_error),
                omitted_image_distance_lower_bound_A=float(omitted_distance_bound),
                maximum_vertex_radius_A=max_radius,
                certified_complete=True,definition='periodic point-atom Voronoi cell; not free volume')
    raise ValueError('Periodic Voronoi completeness not established within explicit image bound')


def configuration_descriptors(structure, mobile='Li', include_voronoi=False):
    symbols=np.array([s.specie.symbol for s in structure]);mobile_indices=np.flatnonzero(symbols==mobile)
    if not len(mobile_indices):raise ValueError('Requested mobile ion absent')
    host=np.flatnonzero(symbols!=mobile);anions=np.flatnonzero(np.isin(symbols,list(ANION_PROXY)))
    cations=np.flatnonzero((symbols!=mobile)&~np.isin(symbols,list(ANION_PROXY)))
    a,b,c=structure.lattice.abc;alpha,beta,gamma=structure.lattice.angles
    values=dict(f_mobile_is_Na=int(mobile=='Na'),f_mobile_atom_fraction=len(mobile_indices)/len(structure),
        f_mobile_count_per_host_atom=len(mobile_indices)/len(host),
        f_volume_per_atom_A3=structure.volume/len(structure),f_mass_density_g_cm3=float(structure.density),
        f_mobile_number_density_cm3=len(mobile_indices)/structure.volume*1e24,
        f_lattice_a_A=a,f_lattice_b_A=b,f_lattice_c_A=c,
        f_lattice_alpha_deg=alpha,f_lattice_beta_deg=beta,f_lattice_gamma_deg=gamma,
        f_lattice_length_anisotropy=max(a,b,c)/min(a,b,c))
    composition=structure.composition.get_el_amt_dict()
    for element in sorted(composition):
        if element!=mobile:values['f_host_fraction_'+element]=composition[element]/len(host)
    # Missing host elements are zero-filled later only for an explicitly
    # enumerated composition schema, not for missing measurements.
    source,target,image,distance=structure.get_neighbor_list(4.5,numerical_tol=1e-8,exclude_self=True)
    vectors=(structure.frac_coords[target]+image-structure.frac_coords[source])@structure.lattice.matrix
    nearest=[];counts25=[];counts30=[];counts35=[];radial=[];angular=[];cat_counts=[];li_nearest=[]
    for i in mobile_indices:
        selected=np.flatnonzero((source==i)&np.isin(target,anions))
        selected=selected[np.argsort(distance[selected])]
        nearest.append(float(distance[selected[0]]) if len(selected) else np.nan)
        counts25.append(int(sum(distance[selected]<=2.5)) if len(anions) else np.nan)
        counts30.append(int(sum(distance[selected]<=3.0)) if len(anions) else np.nan)
        counts35.append(int(sum(distance[selected]<=3.5)) if len(anions) else np.nan)
        if len(selected)>=4:
            four=selected[:4];r=distance[four];radial.append(float(r.std()/r.mean()))
            u=vectors[four]/r[:,None];angles=[]
            for x in range(4):
                for y in range(x+1,4):angles.append(np.degrees(np.arccos(np.clip(u[x]@u[y],-1,1))))
            angular.append(float(sum((np.array(angles)-np.degrees(np.arccos(-1/3)))**2)/5))
        else:radial.append(np.nan);angular.append(np.nan)
        cat_counts.append(int(sum((source==i)&np.isin(target,cations)&(distance<=3.))))
        selected_li=distance[(source==i)&np.isin(target,mobile_indices)]
        li_nearest.append(float(selected_li.min()) if len(selected_li) else np.nan)
    def safe_mean(x):return float(np.nanmean(x)) if np.any(np.isfinite(x)) else np.nan
    values.update(f_nearest_anion_distance_mean_A=safe_mean(nearest),
        f_nearest_anion_distance_min_A=float(np.nanmin(nearest)) if np.any(np.isfinite(nearest)) else np.nan,
        f_anion_CN_2p5A_mean=safe_mean(counts25),f_anion_CN_3A_mean=safe_mean(counts30),
        f_anion_CN_3p5A_mean=safe_mean(counts35),f_anion_CN_3A_std=float(np.nanstd(counts30)) if len(anions) else np.nan,
        f_four_nearest_anion_radial_CV_mean=safe_mean(radial),
        f_four_nearest_anion_tetra_angle_variance_deg2_mean=safe_mean(angular),
        f_framework_cation_CN_3A_mean=safe_mean(cat_counts),
        f_nearest_occupied_mobile_distance_mean_A=safe_mean(li_nearest))
    symmetry=SpacegroupAnalyzer(structure,symprec=.01)
    values['f_DFT_configuration_spacegroup_number']=symmetry.get_space_group_number()
    values['f_Li_point_Voronoi_volume_mean_A3']=np.nan
    values['f_Li_point_Voronoi_volume_std_A3']=np.nan
    voronoi_status={'certified_complete':False,'reason':'not requested in broad candidate screen'}
    if include_voronoi:
        try:
            volumes,voronoi_status=periodic_voronoi_volumes(structure)
            values['f_Li_point_Voronoi_volume_mean_A3']=float(volumes[mobile_indices].mean())
            values['f_Li_point_Voronoi_volume_std_A3']=float(volumes[mobile_indices].std())
        except (ValueError,RuntimeError) as error:
            voronoi_status={'certified_complete':False,'reason':str(error)}
    return values,voronoi_status
