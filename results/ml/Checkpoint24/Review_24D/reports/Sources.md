# Evidence guide

The DOI register separates source identification from use in the calculations. All 22 entries have catalog metadata. Quantitative support comes from the listed files and archived calculations. Mechanism papers supply context unless a numerical use is specified. The [acquisition ledger](../results/Acquisition.csv) records release, rights, file, size and digest. The [catalog table](../results/Evidence_sources.csv) retains titles, metadata, listed rights and any update information. Human-readable citations are also in the [supplied BibTeX](../input/kit/24D_References.bib).

**R01** · [Electrochemical characterisation and modelling of the mass transport phenomena in LiPF6–EC–EMC electrolyte](https://doi.org/10.1016/j.electacta.2008.04.023). Property domain for the historical concentration-only functions. The Chen2020 implementation determines the numerical polynomials.

**R02** · [Temperature and Concentration Dependence of the Ionic Transport Properties of Lithium-Ion Battery Electrolytes](https://doi.org/10.1149/2.0571912jes). Table II and Figure 8 vector traces for the matched EC/EMC reconstruction. The article states CC BY-NC-ND 4.0. Preserve the source locally.

**R03** · [Development of Experimental Techniques for Parameterization of Multi-scale Lithium-ion Battery Models](https://doi.org/10.1149/1945-7111/ab9050). Reference M50 inventory, dimensions and PyBaMM parameter values. No implied MJ1 equivalence.

**R04** · [Aging records and electrode SEM images of LG INR18650 MJ1 cells under two-stage fast charging](https://doi.org/10.17632/75dyz5mt6d.1). Initial MJ1 protocol and eight workbooks, version 1, CC BY 4.0. Cell-level scores are derived from current, voltage, time, capacity and joined surface temperature.

**R05** · [Data for an Advanced Microstructural and Electrochemical Datasheet on 18650 Li-ion Batteries with Nickel-Rich NMC811 Cathodes and Graphite-Silicon Anodes](https://doi.org/10.1016/j.dib.2020.106033). Specimen and acquisition context for the separate EIL releases.

**R06** · [Lithium-ion Battery INR18650 MJ1 3D X-ray CT Data: NMC811 Cathode (EIL-014)](https://doi.org/10.5522/04/12159366). Pristine EIL-014 v1, CC0. A single cathode stack supplies the threshold and connectivity study.

**R07** · [Lithium-ion Battery INR18650 MJ1 Data: 400 Electrochemical Cycles (EIL-015)](https://doi.org/10.5522/04/12159462). EIL-015 v1, CC0. Capacity and time consistency checks on one other specimen.

**R08** · [Influence of NCM Particle Cracking on Kinetics of Lithium-Ion Batteries with Liquid or Solid Electrolyte](https://doi.org/10.1149/1945-7111/ab9a2c). Motivates contrasting inaccessible and wetted faces at equal removed volume.

**R09** · [Quantifying Lattice–Crack–Electrochemical Transport Coupling for Durable, Fast‐Charging Battery Cathodes](https://doi.org/10.1002/aenm.202506427). Motivates separating additional area from reduced length and kinetic response. No imported reaction constant.

**R10** · [On the role of crack electrolyte wetting in the degradation and performance of battery active particles](https://doi.org/10.1016/j.jpowsour.2026.240307). The flux-distribution test distinguishes uniform reaction from transport-weighted and local kinetic closures.

**R11** · [Enhancing power density and cycle life of NMC811 battery cathodes
                    via
                    combined dense calendering and laser patterning](https://doi.org/10.1039/D5EE06773A). Electrode patterning motivates a packing sensitivity at fixed loading. An electrode-scale channel and a particle opening have different length scales.

**R12** · [Three-dimensional bicontinuous ultrafast-charge and -discharge bulk battery electrodes](https://doi.org/10.1038/nnano.2011.38). Motivates checking electronic and ionic continuity together. No transfer of a published rate multiplier.

**R13** · [Time-Resolved X-ray Operando Observations of Lithiation Gradients across the Cathode Matrix and Individual Oxide Particles during Fast Cycling of a Li-Ion Cell](https://doi.org/10.1149/1945-7111/ac3941). Motivates a through-thickness dispersion metric separate from particle surface depletion.

**R14** · [Three-dimensional operando optical imaging of particle and electrolyte heterogeneities inside Li-ion batteries](https://doi.org/10.1038/s41565-023-01466-4). The optical observation convention is checked against archived figure-specific timing.

**R15** · [Research Data supporting "Three-dimensional operando optical imaging of particle and electrolyte heterogeneities inside Li-ion batteries"](https://doi.org/10.17863/CAM.96940). Cambridge release, CC BY 4.0, same bitstream as 23Y. The repeated profiles are historical evidence.

**R16** · [Electrode scale and electrolyte transport effects on extreme fast charging of lithium-ion cells](https://doi.org/10.1016/j.electacta.2020.135854). Motivates separate electrolyte, loading, temperature and negative-electrode checks.

**R17** · [In Situ Measurement of Lithium-Ion Cell Internal Temperatures during Extreme Fast Charging](https://doi.org/10.1149/2.0441914jes). Thermal gradients prevent treating lumped heat as a direct surface sensor prediction.

**R18** · [The Role of Intergranular Cracks on Fast Charging and Accelerated Degradation in Polycrystalline Layered Oxide Cathodes](https://doi.org/10.1002/advs.202515588). Exposed area can change side reactions and durability. No calibrated degradation term.

**R19** · [Mechanistic insights into laser-structured NMC811 cathodes for fast-charging lithium-ion batteries](https://doi.org/10.1016/j.est.2025.119747). Processing and active material loss motivate the count, thickness and void alternatives.

**R20** · [Direct measurement of gaussian distributed radial crystallographic orientations of polycrystalline, layered-oxide secondary particles and their impact on materials utilization in battery cathodes](https://doi.org/10.1016/j.ensm.2021.11.025). Motivates projection of the radial direction into the basal plane. No direct fit of the synthetic texture.

**R21** · [Generating multi-scale Li-ion battery cathode particles with radial grain architectures using stereological generative adversarial networks](https://doi.org/10.1038/s43246-024-00728-5). The supplied library route returned HTTP 404. No virtual particles from it are included.

**R22** · [Homogenization of Anisotropic Lithium Diffusion in Polycrystalline Battery Electrode Particles](https://doi.org/10.1149/1945-7111/aeae77). Motivates a simple directional average as a transport baseline. No borrowed fit to the held networks.

**Supplementary MJ1 check** · [Independent parameter release, v1.0.0](https://doi.org/10.5281/zenodo.15496570), CC BY 4.0. Static source inspection after scoring. It did not establish starting inventories and geometry for the eight Kim cells. No external Python file was executed.

This review contains original numerical results, derivations and selected data for checking them. Attribute the underlying data to the original authors. Figures 1–2 derive from Kim et al., Figure 4 from EIL-015, Figure 5 from the published fit of Landesfeind and Gasteiger and Figure 6 from EIL-014 and independent tests. All other graphics use project simulations. No third-party publication figure is embedded in the review. The original authors retain rights to their materials. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) applies to the source datasets identified with that license in the acquisition ledger. The MJ1 plot data are sampled and processed, with model predictions added. The optical comparison reports derived timing statistics.