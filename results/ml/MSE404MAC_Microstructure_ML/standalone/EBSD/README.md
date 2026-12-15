# From an NMC811 orientation map to simulated lithium flux

**Use the four W01 PDFs in order.** Each file is square and stands alone. The first panel locates the selected window within Site 5. The other three share the same origin, extent and orientation. The comparison windows come from this same specimen.

| Window | Orientation | Segmentation | Model input | FEM output |
|---|---|---|---|---|
| W01 | [Measured orientation](W01/W01_01_Measured_orientation.pdf) | [Registered grains](W01/W01_02_Registered_grains.pdf) | [Directional diffusivity](W01/W01_03_Local_directional_diffusivity.pdf) | [Simulated flux](W01/W01_04_Simulated_lithium_flux.pdf) |
| W03 | [Measured orientation](W03/W03_01_Measured_orientation.pdf) | [Registered grains](W03/W03_02_Registered_grains.pdf) | [Directional diffusivity](W03/W03_03_Local_directional_diffusivity.pdf) | [Simulated flux](W03/W03_04_Simulated_lithium_flux.pdf) |
| W05 | [Measured orientation](W05/W05_01_Measured_orientation.pdf) | [Registered grains](W05/W05_02_Registered_grains.pdf) | [Directional diffusivity](W05/W05_03_Local_directional_diffusivity.pdf) | [Simulated flux](W05/W05_04_Simulated_lithium_flux.pdf) |

[Download the four primary PDFs together](../W01_individual_PDFs.zip) · [Equations and worked examples, see page 8](../Physics_informed_transport.pdf) · [Figure data and checks](../data/EBSD.json)

![Three matched windows from one specimen. W01, W03 and W05 from top to bottom.](Preview.png)

## Captions for the four individual W01 figures

### 1. Measured orientation

**Report caption.** Electron backscatter diffraction (EBSD) orientation map of NMC811, specimen BV-BIL-2, Specimen 1, Site 5. The square view covers the rightmost 449 × 449 pixels of a 599 × 449 scan at 50 nm pitch. The sample normal expressed in crystal coordinates determines the color in a custom trigonal inverse pole figure sector. The angles indicate basal-plane azimuths. The outlined 3.6 × 3.6 µm window starts at scan coordinates (25.2, 6.0) µm. Scale bar, 5 µm.

**Short caption.** Measured orientations locate W01 within a 22.45 µm square section.

### 2. Registered grains

**Report caption.** W01 grain labels at the original 72 × 72 pixel resolution. Four-connected indexed pixels with a symmetry-reduced disorientation of 5° or less were linked before cropping. Gray-green colors distinguish adjacent regions and can repeat across different labels. Thin lines trace indexed grain contacts. Pale pixels were excluded from the conducting domain. W01 has 4,607 indexed pixels out of 5,184. No minimum size filter was used. The 180 labels include 146 single-pixel labels and should not be interpreted as 180 independently resolved physical grains. Scale bar, 1 µm.

**Short caption.** The registered grain map defines the conducting mask and the locations of modeled grain contacts.

### 3. Local directional diffusivity

**Report caption.** Modeled in-plane diffusivity along x, normalized by the basal diffusivity. Each segmented region received a sign-independent crystal axis from its mean orientation dyad. A layered tensor with an assumed basal-to-normal diffusivity ratio of five was rotated and reduced under a local zero out-of-plane flux condition. The mean over indexed W01 pixels is 0.726. The fixed color scale spans 0.2 to 1.0. EBSD provides orientation information. The color scale expresses a model assumption about transport.

**Short caption.** Rotating an anisotropic tensor translates measured grain orientation into a local transport estimate.

### 4. Simulated lithium flux

**Report caption.** Dimensionless steady lithium flux magnitude in the same W01 mask. Concentration decreases from left to right, the remaining boundaries are insulating, and the dimensionless normal interface resistance is 0.015. Each native pixel was divided into 3 × 3 bilinear finite elements. This increases numerical resolution while retaining the original geometric detail. The terminal transport factor was 0.41723 at 216 × 216, compared with 0.41901 at 144 × 144. The triangle above 1.5 indicates saturation in 116 of 41,463 active cells. The maximum was 2.54. Bright regions localize flow in this calculation. They do not establish a measured local diffusivity or a directly imaged ionic current.

**Short caption.** The simulation concentrates flux near narrow paths through the indexed material.

## Comparing the three windows

| Site 5 window | Indexed area | Mean local normalized x diffusivity | Narrowest spanning column (pixels) | Simulated x factor at 144² | Simulated x factor at 216² | Above flux scale |
|---|---:|---:|---:|---:|---:|---:|
| W01 | 88.9% | 0.726 | 51 | 0.41901 | 0.41723 | 116 cells |
| W03 | 87.5% | 0.925 | 1 | 0.06024 | 0.05970 | 40 cells |
| W05 | 80.2% | 0.658 | 31 | 0.16975 | 0.16871 | 41 cells |

**Why compare W01 and W03?** Mean local diffusivity is higher in W03, yet the simulated transport factor is about seven times lower. We identified connected components of the indexed mask touching both x terminals, counted their pixels in each transverse column and took the minimum. W03 has one such pixel at its narrowest column. That constriction makes the result especially sensitive to the decision to insulate unindexed pixels. Missing indexing may have several causes. A missing pixel is insufficient evidence of a physical pore or crack.

**Why include W05?** W05 has the smallest indexed fraction of these windows, yet its transport factor is greater than W03’s. Indexed area alone cannot explain through-transport. These three examples share one specimen, including its preparation history and measurement errors. They are illustrations of the model and do not provide independent validation of the 3D GP.

## Attribution and reproducibility

J. Gott, D. Proprentner, G. West, L. F. J. Piper, R. Docherty, S. J. Cooper and A. Vamvakeros. *Battery Imaging Library. EBSD NMC811 electrode (raw data)*, v1, Zenodo (2025). [Dataset and metadata](https://doi.org/10.5281/zenodo.18037709) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Battery Imaging Library](https://www.batteryimaginglibrary.com).

R. Docherty et al. *Battery Imaging Library. Multi-length scale and multi-modal synchrotron and laboratory battery imaging data for all.* Digital Discovery (2026). [Article](https://doi.org/10.1039/D6DD00321D).

The original signals were converted to orientation colors, cropped and segmented. Tensor projections, finite-element results and figure layouts were generated by the project. The dataset authors do not endorse these calculations. Please keep the attribution with reused material.

[Archive verification](../scripts/verify_ebsd.py) checks the original H5OINA Euler angles, phase mask, spatial pitch, symmetry-aware segmentation, W01 data fingerprints and three reproduced terminal responses against the 23D and 23E records. [Plotting code](../scripts/ebsd_maps.py) redraws the maps from [the compact data](../data/EBSD.npz). The RGB array is organized as row then column. The model arrays use x then y and are transposed once for display. Both scans and windows use y increasing downwards. PDFs and SVGs preserve the native map samples and vector annotations. PNGs are 3900 × 3900 at 600 dpi.
