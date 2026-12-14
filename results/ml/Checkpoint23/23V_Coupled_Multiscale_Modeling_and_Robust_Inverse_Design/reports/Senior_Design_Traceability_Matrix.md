# Traceability to the senior design objectives

**Physics-Informed Machine Learning and Multiscale Simulations for Lithium-Ion Battery Cathode Microstructure Design**

| Original component | Executed work | Review artifact | Decision |
|---|---|---|---|
| Predict effective Li transport | Residual model of normalized directional conductance using an inexpensive solve and physical descriptors | [40 unseen parents](../data/Model_Comparison_Table.csv) and [80 prospective forecasts](../data/Feedback_Improvement.csv) | GO within the simulated domain |
| Identify promising structures | Four prospective pools, six policies and independent refinement | [Search](Prospective_Bayesian_Optimization_Report.md), [design choices](Revised_Microstructure_Design_Guidelines.md) | CONDITIONAL on kinetic and fabrication assumptions |
| DFT and charge density | Lattice displacements, relaxed vacancy band, charge redistribution and sensitivity | [DFT report](DFT_Convergence_and_Migration_Report.md) and [inputs](../data/DFT_Run_Ledger.csv) | CONDITIONAL for the ordered cell |
| BVSE and crystal structures | Archived basal line scans, lattice coordination, orientation frames | [Line scan](../data/BVSE_Basal_Screen.csv), [structures](../data/Material_Registry.csv) | Direction and geometry context |
| MD and kinetic networks | Detection of persistent site changes, independent thermalizations, correlation in an exclusion model | [Motion](MD_Kinetic_Qualification_Report.md) and [typed tensor records](../data/Diffusion_Tensor_Registry.csv) | NO-GO for absolute chemical diffusivity |
| Electrochemical and material evidence | Match temperature, composition, method, specimen, direction and observable before transfer | [Tracer and other evidence](Experimental_Validation_Assessment.md) | GO for tracer controls, NO-GO for full-cell validation |
| Phase evolution | Conserved single-crystal Li fraction with mobility and gradient sensitivity | [Evolution](Phase_Field_Evolution_and_Transport_Report.md) | GO for the closed reduced model |
| Crystallographic microstructures | Synthetic grain assemblies, matched geometry perturbations and one archived EBSD specimen | [Orientation tests](../data/Site5_Assignment.csv) | CONDITIONAL, numerical exclusions apply |
| Spatial Li flux | Normal resistance, tangential interface paths, reservoir exchange and two-cap tests | [Qualification](Three_Dimensional_Flux_Qualification.md) and [field guide](Field_Data_Guide.md) | GO only for admitted fields |
| Simulations inform learning | Correct the coarse solution and update from 126 observed references | [Model study](Physics_Informed_ML_Report.md) | GO on tested families |
| Learning informs simulation | Proposals committed to a local forecast ledger before the next solves | [Forecast hashes](../data/Bayesian_Optimization_History.csv) | GO for workflow, NO-GO for Bayesian superiority |
| Fast charging | Invert normalized uptake for jointly required kinetic scales, compare isotope exchange at known temperature | [900 s interpretation](Multiscale_Parameter_Transfer_Report.md) | NO-GO for cell-level charging claims |

The two objectives share the same verification step. Models propose configurations, simulation adjudicates them, and the next model uses the resulting labels. Material parameters enter only when the physical state and observable match. The [equation index](Equation_Code_Index.md) links the presentation claims to mathematical definitions, implementation entry points and numerical evidence.
