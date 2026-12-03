# Checkpoint22B — Implications for later ML

## What the physics results change

The normalized pore factors are useful conditional computational outputs for **one NMC532 electrode condition**. They do not enlarge the61-path cathode DFT population or create matched atomic-to-electrode labels. The69 pilot cases include correlated directions,ROIs,reconstructions,BC,mesh and solver diagnostics. A successful calculation is not a new independent specimen;the six small direct/CG reference runs are numerical verification only. `new_ML_training_rows` remains zero.

The strongest current design insight is sensitivity:registered CBD reconstructions change normalized pore transport17–21%,while local porosity changes only modestly. Because reconstruction also changes pore volume,this does not isolate placement as the sole cause. BC sensitivity and failed RVE checks show that finite image sampling is a major limit. Segmentation stress ranges are not calibrated experimental error bars. The data do not yet rank synthesizable cathode compositions or predict stability/rate performance.

## Preserve distinct prediction tasks

| Future task | Appropriate inputs/target | Current boundary |
|---|---|---|
| Atomic migration-range prediction | Existing exact phase/path composition,geometry and original DFT range;verified paired BVSE as separate input | Retain frozen CP21 target and grouped validation;no automatic mobility conversion |
| Physical atomic charge mobility | Complete rate/state model,carrier basis,T,SOC and accepted D_sigma | Li2MnSiO4 rates/free energies absent;no target |
| Geometry-to-pore transport | Same-specimen phase masks,connectivity,orientation-to-electrode axes,BC and validated normalized factors | One condition,non-RVE ROIs;no training performed |
| Grain/particle effective transport | Verified local tensors,orientations,GB/cracks/phase/surface physics | Missing quantitative orientation and material parameters |
| Coupled electrochemical performance | Matched scale-specific transport,thermodynamics,reactions,electronic contacts and cell protocol | No verified matched cross-scale tuples |

Do not attach NLR porosity/CBD to an MP or DFT material simply because the formulas are similar. NMC532,NMC811 and Li2MnSiO4 are different materials without verified atomic/specimen correspondence. A heterogeneous“conductivity”target would mix different mechanisms,units,temperature/SOC and physical systems.

## Validation and leakage

All patches,crops,directions,omega reconstructions and solver/refinement views of one source electrode belong to one outer sample family. Shared source images or synthetic descendants cannot appear in both train/test. Future RVE-level labels must pass mesh/BC/segmentation gates before inclusion;the three rejected loose-tolerance outputs cannot be selected as valid labels. Their failures remain visible for reproducibility.

Atomic paired BVSE/DFT inputs and equivalent parents retain CP21 blocking. The existing61 cathode paths still have only4 conservative dependency components. Additional independent cathode frameworks,phase-verified states and external source specimens offer more generalization value than more correlated paths/patches. New untouched studies are needed after repeated historical model selection.

Keep source/sample identifiers,validation/review flags and computation status out of predictors. Post-target transport,tortuosity or sensitivity derived from the same target calculation is explanatory output,not a predictive input. A migration barrier cannot use target-saddle structure at inference unless the prediction task explicitly supplies that calculation.

## XGBoost and AIGINN/IonPath-ALIGNN

Retain both independent pipelines,exact source labels,existing feature-stage registry,nested grouped preprocessing,OOF interfaces and negative results. XGBoost's validated local structural descriptors and verified BVSE correction remain useful atomic controls. Preserve median/GP/RF comparators. Retain AIGINN/IonPath endpoint/virtual-midpoint graph conventions,frozen embeddings and training-only PCA/readouts. No new graph architecture,backbone unfreezing or full BVSE pretraining is justified by these single-electrode physics results.

Future physics-informed constraints should enforce valid target quantity,units,symmetry/PSD,conservation,rate detailed balance and input provenance **when the needed variables are present**. They should not force an Arrhenius/conductivity relationship onto unlabeled or mismatched systems. An additional geometry head,if eventually developed,is a separately validated task rather than an artificial join to current atomistic rows.

## Senior-design priority

Improve same-sample RVE/segmentation/CBD parameter evidence first,then acquire a few genuinely independent specimens or verify a complete small atomic kinetic pilot. Reserve experimental validation before training. Particle/PFM coupling remains a specification until its material inputs exist. This checkpoint supplies a defensible quantitative geometry sensitivity result and an explicit atomic no-go,not a promoted multiscale ML model.
