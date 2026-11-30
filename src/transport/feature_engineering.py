"""Equilibrium structure-only descriptors; no NEB energies or saddle images."""
import numpy as np
from ase.geometry import find_mic

ANIONS={'O','F','S','N','Cl','Br','I'}
HOST_ELEMENTS=['Al','B','C','Co','Cr','F','Fe','Mn','Ni','O','P','S','Si','V']
FEATURES=['mobile_ion_Na','mobile_fraction','volume_per_atom_A3','mass_density_g_cm3',
          'lattice_a_A','lattice_b_A','lattice_c_A','lattice_alpha_deg','lattice_beta_deg','lattice_gamma_deg',
          'lattice_length_anisotropy','mean_mobile_anion_min_A','mean_mobile_anion_count_3A',
          'temperature_K','soc']
FEATURES += ['host_fraction_'+e for e in HOST_ELEMENTS]

def assert_features_safe(features):
    bad=set(features)-set(FEATURES)
    if bad: raise ValueError('Unapproved or target-generating features: '+', '.join(sorted(bad)))
    return True

def structure_features(atoms, mobile='Li'):
    symbols=np.array(atoms.get_chemical_symbols()); mobile_indices=np.where(symbols==mobile)[0]
    anion_indices=np.where(np.isin(symbols,list(ANIONS)))[0]
    if not atoms.pbc.all() or atoms.get_volume() <= 0 or not len(mobile_indices):
        raise ValueError('Periodic valid structure with identified mobile species required')
    p=atoms.cell.cellpar(); result={
        'mobile_ion_Na':float(mobile=='Na'),'mobile_fraction':float(len(mobile_indices)/len(atoms)),
        'volume_per_atom_A3':atoms.get_volume()/len(atoms),
        'mass_density_g_cm3':atoms.get_masses().sum()*1.66053906660/atoms.get_volume(),
        'lattice_a_A':p[0],'lattice_b_A':p[1],'lattice_c_A':p[2],
        'lattice_alpha_deg':p[3],'lattice_beta_deg':p[4],'lattice_gamma_deg':p[5],
        'lattice_length_anisotropy':max(p[:3])/min(p[:3]),
        'mean_mobile_anion_min_A':np.nan,'mean_mobile_anion_count_3A':np.nan}
    host_count=int(np.sum(symbols!=mobile))
    if host_count==0: raise ValueError('Nonempty host framework required')
    for element in HOST_ELEMENTS:
        result['host_fraction_'+element]=float(np.sum(symbols==element)/host_count)
    if len(anion_indices):
        # ASE neighbor list includes periodic images for cutoff counts. MIC is
        # used only for closest-anion distance, never component-wise rounding.
        from ase.neighborlist import neighbor_list
        i,j,d=neighbor_list('ijd',atoms,3.0,self_interaction=False)
        counts=[int(np.sum((i==m)&np.isin(j,anion_indices))) for m in mobile_indices]
        vectors=atoms.positions[anion_indices][None,:,:]-atoms.positions[mobile_indices][:,None,:]
        _, distances=find_mic(vectors.reshape(-1,3),atoms.cell,atoms.pbc)
        result['mean_mobile_anion_min_A']=float(distances.reshape(len(mobile_indices),-1).min(axis=1).mean())
        result['mean_mobile_anion_count_3A']=float(np.mean(counts))
    return result
