# Experimental inputs and evidence levels

**The primary five remain NMC811, LiCoO₂, LiFePO₄, LiMn₂O₄ and LNMO.** Keep Li₂MnSiO₄ as an exploratory polymorph benchmark and NMC532 as a related-chemistry control. [Material registry](../data/Material_Registry.csv) names the phase, state, anisotropy, unresolved coefficients and source IDs. Resolve S identifiers with the [23S registry](../sources/Experimental_Evidence_Registry_23S.csv). [Source hashes](../data/Source_Manifest.csv) identify the local copies. [Endpoint receipts](../sources/Public_Access.json) record current HTTP outcomes.

## A · Synthetic

Thirty-six parents span six design families. These share a clipped spherical envelope, with different seeds, aspect, crystal orientation, access and defects. Radial refers to a basal fast direction following the radius to the seed. The elongated family uses a stretched metric. Grain morphology and crystal orientation are separate design variables. These controls do not estimate a population frequency.

## B · Constrained by experimental sections

The [Battery Imaging Library](https://batteryimaginglibrary.com/) [native NMC811 record](https://zenodo.org/records/18037709) advertises a 4,807,565,491-byte EBSD archive. Reused the 23S matrix bank from one verified Site 5 registration and its [processed record](https://zenodo.org/records/18037703). The 1,605 interior grains provide a frame distribution. Six parents sample without replacement within each realization. The conditional spherical stereology median 0.39254 µm sets the volume-equivalent median at the 12-grid baseline, with the same length on refinement. G41 uses L = 0.917 µm. This sets an illustrative small-domain scale. It cannot establish the actual secondary-particle size, out-of-plane correlations or boundary normals. The inferred median under an oblate model is about 0.300 µm. No new experimental n comes from these six draws.

The [Fuchs et al. study](https://www.nature.com/articles/s43246-024-00728-5) uses stereological inference from sections. Its [database URL](https://batterydata.energy.gov/dataset/nmc811-3d-particle-grain-geometries-virtual-library) returned 404 during the check. No virtual particles were counted as experimental grains. The primary paper's multiscale layout informed the original illustration sequence.

## C · Directly measured phase geometry

The archived [uncalendered](https://www.nlr.gov/media/docs/libraries/tsdc/caebat/nmc-1-uncal-withcbd-w001-binarized.tif) and [calendered](https://www.nlr.gov/media/docs/libraries/tsdc/caebat/nmc-1-cal-withcbd-w001-binarized.tif) NMC532 volumes were rehashed and decoded. Their native edges are 252 and 253 voxels. Class 1 is active. The volume fractions reproduce 0.412865 and 0.501076. Convert TIFF z,y,x to x,y,z, using the central 18³ voxels, pitch 0.398 µm and domain 7.164 µm. The calendered crop spans all axes. The uncalendered crop spans none. Both full source volumes contain spanning material. Local cropping changes this answer. These are related loading-1 conditions, without registered one-to-one voxel correspondence. No processing benefit can be inferred from the pair.

CT uses a single phase placeholder with identity frame and isotropic unit coefficient. No grain segmentation, crystal orientation or ionic current was observed. The [3D FIB–EBSD paper](https://doi.org/10.1016/j.jpowsour.2020.229148) does not supply a verified matching numeric stack here. To admit measured grains require consistent IDs, rotation convention, field of view, slice alignment residuals, pitch, phase/missing masks, specimen and data-use terms. Geometry accepts a registered integer volume and rotation table. No primary cathode meets all of those conditions in this checkpoint.

## Independent state data

The [LNMO operando study](https://www.nature.com/articles/s41467-024-55010-6) and [OSF record](https://osf.io/a7knf/) resolve three particle series. The indexed reconstruction archives are 614,946,405, 162,326,647 and 187,729,508 bytes. No explicit node license was recorded. The existing qualified state table includes 50 primary-particle scans used in Fig. 102 and 13 matched supplementary scans. The single Bragg component and a moving phase front cannot uniquely recover a diffusion tensor or normal grain transfer. No additional large download was necessary. Reuse remains local.

LiCoO₂ [tracer measurements](https://doi.org/10.1021/acs.chemmater.3c00359) and [electrode protocols](https://doi.org/10.6084/m9.figshare.30879488) supply distinct observables. LiFePO₄ [alignment](https://doi.org/10.1039/C9RA05284D) and [channel diffraction](https://doi.org/10.1038/nmat2251) justify the direction. LiMn₂O₄ [tracer profiles](https://doi.org/10.1039/C9CP05128G) motivate a sheet mechanism, while the separate [film challenge](https://doi.org/10.1021/acs.jpcc.0c06375) warns against transfer. None of these datasets gives paired independent 3D lithium-flux truth.
