# Checkpoint22B — Grain orientation and particle transport

## What the imaging evidence supports

The source namespace remains explicit:gallery scan14 isEDS;[Zenodo dataset14](https://zenodo.org/records/17944360) is raw3D-EBSD **slice14** from gallery scan98/sample52,pristine NMC811. The previously verified catalogue gives0.1µm scan spacing and512×512×100 nominal scan dimensions,not a reconstructed numeric orientation field.

A bounded byte-range inspection now parses the actual ZIP directory. Only30,519bytes were fetched from the1,706,587,959-byte archive. It contains one compressed member,`3D_EBSD_CathodeParticle_RawPatterns_Slice (14).up2`,with uncompressed size2,215,383,106bytes. There are no separate small ANG/CTF/XML/JSON calibration files in this ZIP directory. The UP2 member itself was not fully downloaded or inspected;do not conclude that all possible calibration information is absent from it or from other source records. Source MD5/CRC metadata is retained,but no full ZIP hash or member CRC verification is claimed from a directory-only probe.

The locally inspected processed2D area2 archive has rendered IPF/FSD/band-contrast images,with no numeric orientation/phase/confidence array. Area1 is uninspected. RGB colours are not inverted into Euler angles or quaternions. Public availability of raw patterns does not by itself establish a calibrated indexing input.

**Indexing decision: blocked on current verified inputs.** No calibrated local pattern subset,phase/symmetry model,PC/tilt convention or confidence data is verified. The optional kikuchipy/PyEBSDIndex/h5py packages are not installed,and no extensive dependencies or full raw archive were acquired. No guessed70° tilt,pattern center or lattice constant was used. Numeric orientation extraction requires the exact metadata listed in `orientation_feasibility_gates.csv`,or an indexed orientation file from the data owners. Calibration and convention requirements follow the [kikuchipy reference-frame](https://kikuchipy.org/en/stable/tutorials/reference_frames.html) and [indexing](https://kikuchipy.org/en/stable/tutorials/hough_indexing.html) documentation.

A feasible future indexing pilot first obtains a few source patterns plus detector/sample geometry,PC convention,phase/lattice/point group and grid coordinates. Validate the indexing by experimental/simulated pattern agreement,confidence and independent region checks. Only then estimate grain segmentation/misorientation;serial-slice registration and FIB distortions must pass before3D grain connectivity or GB area can be calculated.

## Crystal-to-particle transport specification

\[
\mathbf D_g^p=\mathbf R_g\mathbf D_g^c\mathbf R_g^T,\qquad
\mathbf R_g\mathbf R_g^T=\mathbf I,\quad\det\mathbf R_g=1.
\]

The implementation validates a finite,real,symmetric positive-semidefinite D and a proper rotation. Synthetic anisotropic/blocked-direction tests preserve trace/eigenvalues and reject reflections or negative eigenvalues. No material D or grain orientation is assigned. The tensor quantity must be typed:tracer,collective charge and chemical tensors cannot be mixed merely because all have m²/s units.

For chemical transport,solve molar conservation with j=−M grad(mu_chem). A Fickian j=−D_chem grad(c) form requires its own thermodynamic and phase assumptions. Within each grain,the tensor is rotated into the same particle frame. Across GBs,normal molar flux is conserved and a declared chemical-potential/segregation/transfer law is needed. A simple partition-free concentration example is j_n=P_c(c1−c2),with P_c in m/s and R_c=1/P_c in s/m. In a chemical-potential transfer law the coefficient has different units,mol²/(J·m²·s);these coefficients are not interchangeable.

For an ideal layered scalar test with perfect interfaces,normal D is the harmonic mean and tangential D the volume-weighted arithmetic mean. With partition-free interface resistances,R_c,the normal coefficient is L/[sum(L_g/D_g)+sum(R_c)]. The existing finite-volume tests reproduce the perfect-interface series/parallel limits. This is an analytical specification and synthetic verification,not an implemented general anisotropic grain/GB finite-element solver.

## Material inputs still required

| Mechanism | Required evidence | Consequence if missing |
|---|---|---|
| Lattice anisotropy | Validated tensor at matched phase,SOC,T and quantity definition | Cannot calculate particle diffusion from orientation alone |
| Grain architecture | Registered numeric orientations,grain labels,size/shape and boundary network | Morphological radial axes cannot replace lattice axes |
| GB transport | GB character,chemistry,segregation,thickness and normal/tangential kinetics | Bulk DFT hops cannot stand in for GB resistance |
| Particle surface | Particle geometry,wetting,intercalation kinetics and mechanical conditions | Effective response depends on boundary driving |
| Cracks | Measured geometry,connectivity and whether dry/electrolyte-wetted/electronically isolating | Cracks may block solid paths or create electrolyte access;no universal sign |
| Phase boundaries | Partition/free-energy/transfer rules and evolving geometry | A single constant tensor cannot span arbitrary phase coexistence |
| SOC and stability | Matched concentration/phase/T,defect chemistry and structural stability | No synthesis-qualified or operating-state material prediction |

The Fuchs virtual-grain source describes morphology rather than a verified lattice-orientation field,and the NLR CT cannot resolve crystallographic orientation. NMC811 grain images are not matched to NMC532 electrode images or the separate Li2MnSiO4 atomic candidate. Conditional simulations may eventually combine independently sourced parameters,but must retain that assumption status. `particle_transport_spec_v1.json` is the current deliverable;real-particle transport remains blocked.
