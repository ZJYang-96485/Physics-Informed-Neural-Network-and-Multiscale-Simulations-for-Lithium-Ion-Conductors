# Checkpoint 23A figure captions

## Figure 1. Bayesian active learning for cathode research

The transport lane predicts the O’Regan apparent chemical diffusivity under the LG M50 GITT protocol. The structural lane predicts nonspin PBE sampled profile ranges with a BVSE-assisted AIGINN readout. Gaussian posterior uncertainty prioritizes whole acquisitions in either lane. Each train/test evaluation retains its own independent units and target.

**Presentation.** Two predictors share an acquisition workflow, while each retains its own physical target.

**Research provenance.** Historical 22N/22Q study contracts and 23A active learning engine

## Figure 2. Acquisition pools and independent units

The archived GITT rows describe two donor cells and 20 curves. The structural archive describes 1,681 Li paths within 826 framework groups and 594 host-chemistry components. The independent LG MJ1 release supplies three correlated reductions on each branch. None of the three tomography parent geometries has a matched quantitative chemical-diffusivity label.

**Presentation.** Curves, donor cells, framework groups and model reductions have different statistical roles.

**Research provenance.** 22Q ORegan data; 22N group registry; 23A Kuhn and tomography inventories

## Figure 3. How integrated variance reduction selects a batch

The Gaussian surrogate conditions first on endpoint observations and considers three distinct batches. The selected batch maximizes the reference-weighted reduction in latent variance, accounting for correlation among observations in the same batch. The example uses synthetic response values and illustrates the acquisition equation.

**Presentation.** Illustrative Gaussian-process example with correlated within-group observation noise.

**Research provenance.** Cohn et al., 10.1613/jair.295, and Rasmussen & Williams, GPML Ch. 2

## Figure 4. AIGINN improves under host-balanced acquisition

AIGINN readouts are retrained after whole-group acquisitions using 24 common initial hosts, four paired seeds per three outer folds and a frozen MPT representation. Right-panel intervals are conditional host-component bootstrap intervals. At 120 hosts, IVR and random train on different numbers of pathways. The dashed archived ensemble uses all original training data and serves as context.

**Presentation.** Fixed 22N readout, frozen endpoint embeddings and three locked host-chemistry folds.

**Research provenance.** 23A structural retraining runs and host-cluster bootstrap, locked 22N splits

## Figure 5. Curve acquisition does not improve XGBoost reliably

Each curve is acquired as a whole. One LG M50 donor is used for acquisition and the other is held out, then reversed. The two outer holdouts support only conditional comparisons. All four policies converge to the same training curve set. Test points on individual curves are correlated.

**Presentation.** The two LG M50 donor cells give different rankings of the acquisition policies.

**Research provenance.** 23A transport retraining runs, 22Q LG M50 GITT data

## Figure 6. Where IVR acquires structural evidence

The left panel projects six standardized host-mean descriptors into two visualization-only components. The held-out chemistry fold is excluded. The right panel counts frameworks covered, which generally varies with the number of paths per host. The GP scores candidates in a physical/BVSE and frozen embedding space.

**Presentation.** Two-dimensional standardized chemistry/pathway projection for one held-out fold and one paired seed.

**Research provenance.** 23A acquisitions and locked 22N labels and archive features

## Figure 7. Label cost changes the structural comparison

Matched pathway ceilings are replayed by actually retraining readouts on the last whole-group prefix within each ceiling. The exact fits can leave a few paths of unused capacity. Acquired path count is a label-volume proxy. Model wall-clock time and simulated or experimental label cost are distinct.

**Presentation.** Exact AIGINN refits using whole groups at matched ceilings on archived DFT pathway counts.

**Research provenance.** 23A exact cost-refit records and the grouped acquisition trace

## Figure 8. Real microstructure, missing paired transport labels

Three archived 0.1 μm-voxel 3D subvolumes come from distinct NCM83 solid composite cathode tomograms. Panels show central slices and direction-dependent pair statistics from the complete subvolumes. No physically measured response is joined to these cubes, and no numerical transport solve was run.

**Presentation.** NCM83 solid composite cathode tomograms show morphology variation in three independent scan parents.

**Research provenance.** Tomograms under DOI 10.22029/jlupub-18458, 23A directional two-point statistics

## Figure 9. Fifteen cathodes, five provisional structures

The screening matrix preserves the original 15-material scope. The score scale reflects 22Q evidence assignments for five criteria. Phase geometry is a provenance flag. LNMO now has two experimentally refined average coordinates, while the study retains limits around phase-specific transport and explicit vacancy configurations.

**Presentation.** Rubric scores summarize decision inputs and differ from quantitative transport measurements.

**Research provenance.** 22Q rubric, 23A LNMO coordinates from 10.1021/cm301148d

## Figure 10. The LMSO–LNMO decision depends on missing evidence

Each curve varies the same additive LNMO score penalty under one inherited weighting profile while hypothetically allowing LNMO to compete. The release of the eligibility gate is a distinct prerequisite. The threshold favors a targeted qualification measurement before changing the provisional cohort.

**Presentation.** Resolved average phases advance LNMO qualification. Explicit vacancy pathways and phase-matched transport are pending.

**Research provenance.** 22Q scenario scores, 23A sensitivity analysis and Cabana et al. neutron tables

## Figure 11. Crystal structures for the five provisional selections

All five drawings use the archived cell matrix and atom coordinates. Oxygen polyhedra use selected periodic first coordination shells, guided by the representative cation valences and host geometry. Projection overlays can obscure sites. The separate P18 panel shows the independently mapped endpoint displacement in a 127-atom LMSO cell and makes no barrier or rate claim.

**Presentation.** Archive cells, Li sites and representative nearest-oxygen coordination environments.

**Research provenance.** 22Q archived structure coordinates and 22P locked P18 unrelaxed endpoint request

## Figure 12. Which physical measurements to acquire next

Illustrative utilities encode which decisions prospective investigations would inform. In prerequisite order, recover state and specimen correspondence, qualify directional reference energetics, validate atomistic rates and then fit physical continua. All prospective oracle labels are null.

**Presentation.** Sequence by decision value and prerequisite. All physical work shown is prospective.

**Research provenance.** 23A prospective acquisition register and analytic physical validation design
