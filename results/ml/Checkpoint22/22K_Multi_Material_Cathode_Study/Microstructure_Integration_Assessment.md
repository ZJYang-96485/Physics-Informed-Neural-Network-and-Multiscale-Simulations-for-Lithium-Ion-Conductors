# Microstructure integration assessment

**No new verified atomic–particle–electrode transport tuple is available.** The existing RVE conclusion remains **NO-GO — Representative-volume qualification not achieved**. All prior solver and qualification artifacts are preserved; no geometry solver, physical simulator or image indexing is run.

| candidate_id   |   local_catalogue_scans |   distinct_catalogue_sample_IDs |   electrode_scale_catalogue_scans | opportunity                                                                                                               |
|:---------------|------------------------:|--------------------------------:|----------------------------------:|:--------------------------------------------------------------------------------------------------------------------------|
| LMSO           |                       0 |                               0 |                                 0 | phase/defect pilot; particle-size and coating context; weak current electrode-image linkage                               |
| LFP            |                       6 |                               2 |                                 2 | strongest literature foundation for an anisotropic/phase-separating particle study after separate parameter qualification |
| LCO            |                       5 |                               4 |                                 1 | strongest direct orientation/tracer contrast; useful tomography leads after specimen and transport-phase verification     |
| NFP_O          |                       0 |                               0 |                                 0 | controlled Li/Na comparison from a common precursor, with phase and contact resistance kept explicit                      |
| NVP            |                       0 |                               0 |                                 0 | strongest Na process/morphology/GITT comparison; acquire matched structures and images before quantitative coupling       |

The LFP/LCO rows are local catalogue metadata, not newly acquired image volumes. LFP cell CT and TEM do not automatically resolve a representative 3D pore/CBD or grain-orientation field. LCO’s XANES-CT electrode lead includes LCBO solid electrolyte; its conductive phases and interfaces differ from an electrolyte-filled NMC composite. Generic Na-ion cell scans do not identify either NFP or NVP chemistry. No formula-to-specimen join is accepted.

## Scale-specific evidence

LFP offers a strong anisotropy/channel-blocking and phase-separation foundation; LCO offers a direct orientation/tracer comparison and more specific imaging leads. These are the strongest near-term particle-model references. NVP is the strongest Na process/morphology comparison, but local atomic paths and a resolved electrode volume are both missing. LMSO remains the parent/path pilot, with coating/particle literature but no matched transport specimen. NFP provides the controlled Li/Na precursor comparison with substantial phase/processing constraints.

For each material, the registry separately records morphology, orientation, grain boundaries, porosity, tortuosity, CBD and interface evidence. Published 2D microscopy, BET pore information or electrode recipe fractions are not substituted for 3D phase masks or volumetric porosity. Grain boundaries are not assumed to be universally fast; conductivity improvements from carbon may concern electrons and contacts as well as ions.

## Preserve the existing NO-GO result

The previous finite-volume work describes normalized electrolyte-pore transport in one NMC532 condition. Its largest uniform blocks are 126³ native voxels, with 0.398 µm voxels. The approximately 100.296 µm source extent is smaller than the nominal 160 µm coating. Size, spatial and CBD-reconstruction gates and whole-coating coverage fail; numerical acceptance alone does not establish representativeness. Eight spatial octants are not independent specimens. No factor is transferred to LFP, LCO, NFP, NVP or LMSO.

## A consistent future coupling

For an accepted atomic kinetic network, directional rates require an accepted common saddle and endpoint energies:

\[k_{i\to j}=\nu_{ij}\exp[-(G^\ddagger_{ij}-G_i)/(k_BT)].\]

Reverse rates must be consistent with equilibrium occupancies/detailed balance. A stored max-minus-min profile cannot automatically supply them. Occupancy, disorder, correlation and network completeness determine long-time tracer and collective transport. Under a specified carrier convention, collective charge diffusion relates to conductivity through \(\boldsymbol\sigma=nq^2\mathbf D_\sigma/(k_BT)\); replacing \(\mathbf D_\sigma\) with tracer or chemical diffusivity requires additional assumptions and evidence.

An oriented solid grain requires \(\mathbf D_{lab}=\mathbf R\mathbf D_{crystal}\mathbf R^T\), plus verified boundary/interface laws. Particle chemical transport also requires thermodynamic and electron/ion-coupling information. A possible future phase-field description uses a free-energy functional \(F[\theta]\), \(\mu=(1/\rho_s)\delta F/\delta\theta\), and \(\rho_s\partial_t\theta=-\nabla\cdot\mathbf j\), with \(\mathbf j=-\mathbf L\nabla\mu\). Here \(\theta\) is site occupancy, \(\rho_s\) site density and \(\mathbf L\) an independently qualified mobility tensor. Free energy, gradient/interface energy, elasticity, reactions and boundary conditions are additional inputs. These are definitions for a future model, not fitted parameters or simulated results.

Pore-phase geometric transport and solid-lattice transport remain different fields. An NMC pore factor cannot be multiplied by an unrelated cathode’s hop barrier to produce effective electrode conductivity. Preserve solid, pore/electrolyte, electron/CBD and interfacial constitutive laws until a specimen-consistent model and RVE are qualified. The [quantity/input contract](multiscale_quantity_and_input_contract.csv) lists the missing inputs.
