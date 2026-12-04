"""Curated primary-literature evidence, exported without copying source text.

The notes below are human-readable research extractions from the cited original
publisher/author pages consulted in this checkpoint. Re-running is offline;
it does not imply a new literature search or retrieve an experimental dataset.
"""
import re
import pandas as pd
from common import *
environment()

PAPERS=[]
def paper(key,systems,title,authors,year,journal,doi,url,access,phase,methods,conditions,finding,limit):
    PAPERS.append(dict(reference_id=key,candidate_ids=systems,title=title,authors=authors,year=year,journal=journal,
        doi=doi,primary_url=url,evidence_access=access,composition_and_phase=phase,method=methods,
        conditions=conditions,evidence_note=finding,source_limit=limit,
        original_research=True,full_original_text_copied=False,new_training_label=False,
        literature_search_date_local='2026-12-04',retrieved_UTC=None))

paper('Sato2012','LMSO','Redetermination of the low-temperature polymorph of Li2MnSiO4 from single-crystal X-ray data',
 'Sato, M. and Ishigaki, T. and Uematsu, K. and Toda, K. and Okawa, H.',2012,'Acta Crystallographica E',
 '10.1107/S1600536812035040','https://journals.iucr.org/e/issues/2012/09/00/wm2658/index.html',
 'publisher full crystallographic article','Li2MnSiO4; low-temperature Pmn21',
 'single-crystal XRD; hydrothermal synthesis','295 K diffraction',
 'Ordered parent-site model; archived CP18 coordinate linkage applies specifically to mp-559240.',
 'Parent structure evidence does not qualify a vacancy minimum, saddle or cycled specimen.')
paper('Jia2017','LMSO','Exploring ion migration in Li2MnSiO4 for Li-ion batteries through strain effects',
 'Jia, M. and Wang, H. and Sun, Z. and Chen, Y. and Guo, C. and Gan, L.',2017,'RSC Advances',
 '10.1039/C7RA03528D','https://pubs.rsc.org/en/content/articlehtml/2017/ra/c7ra03528d',
 'publisher indexed full-text sections','Pmn21 Li2MnSiO4; strain-specific configurations',
 'VASP PAW PBE+U; CI-NEB; 500 eV; reported 2x2x2 k mesh',
 'reported 31 Li plus one vacancy; biaxial strain -5 to +5%; endpoint force criterion 0.02 eV/A',
 'Unstrained paths include 0.77/0.88 eV steps and a 0.78 eV zigzag channel; a cross-layer proposal costs 1.90 eV.',
 'Do not identify these paths with CP22J by length alone. Exact U, cell basis and electronic branch need source/SI reconciliation.')
paper('Fisher2013','LMSO','Defect chemistry and lithium-ion migration in polymorphs of the cathode material Li2MnSiO4',
 'Fisher, C. A. J. and Kuganathan, N. and Islam, M. S.',2013,'Journal of Materials Chemistry A',
 '10.1039/C3TA00111C','https://pubs.rsc.org/en/content/articlelanding/2013/ta/c3ta00111c',
 'publisher abstract and author manuscript lead','Pmn21, Pmnb, P21/n and Pn LMSO',
 'atomistic potential simulations; defect energetics and migration surfaces','four polymorphs; theoretical bulk structures',
 'Curved migration and favorable Li/Mn antisite disorder motivate phase- and defect-resolved analysis.',
 'Empirical-potential activation energies are not DFT-NEB training targets.')
paper('Liu2018','LMSO','Improved cycling performance and rate stability of ITO-compounded Li2MnSiO4 for lithium-ion batteries',
 'Liu, J. and Li, Y. and Yang, S. and Ai, J. and Lai, C. and Xu, Q.',2018,'RSC Advances',
 '10.1039/C8RA00624E','https://pmc.ncbi.nlm.nih.gov/articles/PMC9078729/',
 'primary full text; Table 2 and sections 2.4/3.1/3.2','pristine phase mixture; ITO-modified Pmn21-rich LMSO composite',
 'sol-gel synthesis; SEM/TEM; CV/EIS; Warburg-derived apparent diffusivity',
 'cell tests state 293.15 K; diffusion equation states 298.15 K; pristine versus 3 wt% ITO; 80:10:10 active/carbon/binder',
 'Table 2 reports 7.84e-17 and 3.67e-16 cm2/s for pristine and modified specimens; modified particles are 20-50 nm.',
 'Temperature statements differ; SOC and exact local structure linkage are not established. Composite response is not intrinsic ionic conductivity.')
paper('Morgan2004','LFP','Li conductivity in LixMPO4 (M = Mn, Fe, Co, Ni) olivine materials',
 'Morgan, D. and Van der Ven, A. and Ceder, G.',2004,'Electrochemical and Solid-State Letters',
 '10.1149/1.1633511','https://ceder.berkeley.edu/publications/essl-7-2-A30-2004.pdf',
 'author-hosted primary manuscript','olivine LixMPO4; dilute and concentrated Li states',
 'first-principles Li migration; electron-transport limitation explicitly separated',
 'concentration-dependent configurations; electronic publication December 2003, journal issue 2004',
 'One-dimensional Li channels have much harder transverse hops; chemical diffusion can be limited by electron transport.',
 'The original dataset cites year 2003; use DOI and issue year 2004. Local barriers retain their original conventions.')
paper('Nishimura2008','LFP','Experimental visualization of lithium diffusion in LixFePO4',
 'Nishimura, S. and Kobayashi, G. and Ohoyama, K. and Kanno, R. and Yashima, M. and Yamada, A.',2008,'Nature Materials',
 '10.1038/nmat2251','https://www.nature.com/articles/nmat2251','publisher article/figure descriptions',
 'olivine LixFePO4','high-temperature neutron diffraction and maximum entropy nuclear-density analysis',
 'Li0.6FePO4 density map at 620 K',
 'Curved [010] lithium distribution directly supports the anisotropic channel geometry.',
 'A density map supplies a pathway observation, not an absolute room-temperature diffusion coefficient.')
paper('Sugiyama2011','LFP','Magnetic and diffusive nature of LiFePO4 investigated by muon spin rotation and relaxation',
 'Sugiyama, J. and others',2011,'Physical Review B',
 '10.1103/PhysRevB.84.054430','https://journals.aps.org/prb/abstract/10.1103/PhysRevB.84.054430',
 'publisher abstract; numerical value explicit','polycrystalline LiFePO4',
 'zero/longitudinal-field muSR; local field fluctuation and jump model',
 '1.8-500 K measurements; reported diffusivity at 300 K',
 'Estimated local Li diffusivity is approximately 3.6e-10 cm2/s at 300 K, assuming regular-site/interstitial jumps.',
 'Local jump-model diffusivity is not a GITT chemical diffusivity or an electrode effective coefficient; full experimental tables not accessed.')
paper('Amin2008','LFP','Ionic and electronic transport in single crystalline LiFePO4 grown by optical floating zone technique',
 'Amin, R. and Maier, J. and Balaya, P. and Chen, D. P. and Lin, C. T.',2008,'Solid State Ionics',
 '10.1016/j.ssi.2008.01.079','https://www.sciencedirect.com/science/article/abs/pii/S0167273808001355',
 'publisher abstract/preview','optical-floating-zone single-crystal LiFePO4',
 'orientation-resolved ionic/electronic conduction and chemical diffusion; site-occupancy diffraction',
 'extended temperature range; exact conductivity tables unavailable in preview',
 'Directly separates carrier types and links transport to orientation and Fe occupancy on Li sites.',
 'No numerical conductivity is extracted from an inaccessible table or inferred using Nernst-Einstein.')
paper('Malik2010','LFP;NFP_O','Particle size dependence of the ionic diffusivity',
 'Malik, R. and Burch, D. and Bazant, M. and Ceder, G.',2010,'Nano Letters',
 '10.1021/nl1023595','https://web.mit.edu/bazant/www/papers/pdf/Malik_2010_NanoLetters_Li_mobility.pdf',
 'author-hosted primary manuscript/abstract','one-dimensional-channel materials; LiFePO4 example',
 'defect/channel-blocking theoretical model','finite particle size and blocking defects',
 'Particle size can change effective transport in blocked 1D channels beyond the simple shorter-distance effect.',
 'A material-specific defect population is needed; this is not a universal empirical D versus particle-size law.')
paper('Cogswell2012','LFP','Coherency strain and the kinetics of phase separation in LiFePO4 nanoparticles',
 'Cogswell, D. A. and Bazant, M. Z.',2012,'ACS Nano',
 '10.1021/nn204177u','https://web.mit.edu/bazant/www/papers/pdf/Cogswell_2012_ACS_Nano_ASAP.pdf',
 'author-hosted primary manuscript','LiFePO4/FePO4 nanoparticle phase separation',
 'reaction-limited phase-field with anisotropic elastic coherency',
 'particle size, temperature, reaction current and elastic boundary conditions',
 'A future particle model requires a free-energy description, interfacial energy, elasticity and surface reaction kinetics as well as transport.',
 'Published fitted parameters are phase- and model-specific; no parameter is adopted or simulation run here.')
paper('VanDerVen2001','LCO','Lithium diffusion mechanisms in layered intercalation compounds',
 'Van der Ven, A. and Ceder, G.',2001,'Journal of Power Sources',
 '10.1016/S0378-7753(01)00638-3','https://ceder.berkeley.edu/publications/jps-97-529-2001.pdf',
 'author-hosted primary manuscript','layered LixCoO2',
 'first-principles concentration-dependent vacancy migration',
 'state of charge changes Li content, layer spacing and Co valence',
 'Divacancy migration and concentration-dependent host geometry make a single composition-agnostic barrier inadequate.',
 'Mechanism evidence does not verify the vacancy count or electronic branch of each repository record.')
paper('Devi2022','LCO;LFP;LMO','Effect of exchange-correlation functionals on the estimation of migration barriers in battery materials',
 'Devi, R. and Singh, B. and Canepa, P. and Sai Gautam, G.',2022,'npj Computational Materials',
 '10.1038/s41524-022-00837-0','https://www.nature.com/articles/s41524-022-00837-0',
 'publisher indexed methods/results','multiple electrodes and solid electrolytes; LCO, LFP and LMO included',
 'DFT-NEB comparisons of GGA, SCAN and Hubbard-corrected variants',
 'different vacancy/charge choices; endpoint relaxation and XC-specific calculations',
 'XC, Hubbard correction and charge handling affect migration estimates; original functional labels require record-level reconciliation.',
 'Source-wide methodology is not per-run convergence proof, and experimental activation energies can include other processes.')
paper('Ohishi2022','LCO','Operando muon spin rotation and relaxation measurement on LiCoO2 half-cell',
 'Ohishi, K. and others',2022,'ACS Applied Energy Materials',
 '10.1021/acsaem.2c02175','https://pubs.acs.org/doi/10.1021/acsaem.2c02175',
 'publisher abstract and experimental context','LixCoO2 half-cell; x approximately 0.9-0.2',
 'operando muSR during charge/discharge',
 '300 K; 3.0-4.7 V half-cell operation',
 'Local jump-derived Li diffusion spans about 1e-12-1e-11 cm2/s over the investigated state-of-charge range.',
 'Method, sample and SOC differ from older ex-situ muSR and from chemical diffusion measurements.')
paper('Uxa2023','LCO','Lithium-ion diffusion in near-stoichiometric polycrystalline and monocrystalline LiCoO2',
 'Uxa, D. and others',2023,'Chemistry of Materials',
 '10.1021/acs.chemmater.3c00359','https://pubs.acs.org/doi/10.1021/acs.chemmater.3c00359',
 'publisher abstract/results and institutional author manuscript','near-stoichiometric LCO; single crystals and roughly 70 nm grains',
 'isotope exchange and secondary ion mass spectrometry',
 '200-700 degrees C; ab and c directions; polycrystalline comparison',
 'Tracer diffusion is strongly anisotropic; reported activation enthalpies are 0.75 eV in polycrystals and 0.94 eV along c.',
 'High-temperature tracer activation enthalpy is not an individual NEB hop label or proof that all grain boundaries are harmless.')
paper('Zhu2013','NFP_O;LFP','Comparison of electrochemical performances of olivine NaFePO4 in sodium-ion batteries and olivine LiFePO4 in lithium-ion batteries',
 'Zhu, Y. and Xu, Y. and Liu, Y. and Luo, C. and Wang, C.',2013,'Nanoscale',
 '10.1039/C2NR32758A','https://pubs.rsc.org/en/content/articlelanding/2013/nr/c2nr32758a',
 'publisher abstract and author-hosted manuscript conclusions','carbon-coated olivine NaFePO4 and LiFePO4 from a common FePO4 precursor',
 'GITT, EIS and CV; electrochemical ion exchange',
 'approximately 80 nm spherical particles; 0.1 C cycling comparison',
 'Na chemical diffusion is lower and contact/charge-transfer resistance higher in this controlled comparison; cycling remains reversible.',
 'Absolute D curves and exact temperature are not digitized; metastable olivine must not be confused with maricite.')
paper('Ong2011','NFP_O;NFP_M;NCO;LFP;NVP','Voltage, stability and diffusion barrier differences between sodium-ion and lithium-ion intercalation materials',
 'Ong, S. P. and Chevrier, V. L. and Hautier, G. and Jain, A. and others',2011,'Energy & Environmental Science',
 '10.1039/C1EE01782A','https://eta-publications.lbl.gov/publications/voltage-stability-and-diffusion',
 'author/laboratory publication page and primary manuscript','Li/Na layered, olivine, maricite and NASICON structures',
 'first-principles comparative intercalation and migration','paired structure families; phase stability treated explicitly',
 'The Li-to-Na barrier trend depends on the host family; a larger ion is not a universal monotonic penalty.',
 'Matched hosts, occupancy and charge conditions are required before any cross-ion interpretation.')
paper('Aksyonov2018','NFP_O;LFP;LMO','Understanding migration barriers for monovalent ion insertion in transition metal oxide and phosphate based cathode materials: a DFT study',
 'Aksyonov, D. A. and Fedotov, S. S. and Stevenson, K. J. and Zhugayevych, A.',2018,'Computational Materials Science',
 '10.1016/j.commatsci.2018.07.057','https://www.sciencedirect.com/science/article/pii/S0927025618304920',
 'publisher abstract and methods/results preview','Li/Na/K spinels, olivines and tavorites',
 'VASP PAW PBE; 400 eV; DFT+U and BVEL comparisons',
 'different alkali fillings; k-point density 0.2-0.3 inverse A; exact U and per-run choices need full source mapping',
 'Local distance contraction alone has limited predictive power; electrostatics and lattice/site energies are additional factors.',
 'The repository retains GGA metadata for some records although this paper uses multiple protocols; do not silently relabel them.')
paper('Tealdi2016','NFP_O;LFP','Feeling the strain: enhancing ionic transport in olivine phosphate cathodes for Li- and Na-ion batteries through strain effects',
 'Tealdi, C. and Heath, J. and Islam, M. S.',2016,'Journal of Materials Chemistry A',
 '10.1039/C5TA09418F','https://pubs.rsc.org/en/content/articlehtml/2016/ta/c5ta09418f',
 'publisher indexed abstract','olivine LiFePO4 and NaFePO4',
 'atomistic potentials and molecular dynamics','lattice strain and blocking defects',
 'Strain-dependent channel geometry and antisite populations motivate separate structural and defect variables.',
 'Published MD results remain separate fidelity and are not new DFT or experimental labels.')
paper('Song2014','NVP','First exploration of Na-ion migration pathways in the NASICON structure Na3V2(PO4)3',
 'Song, W. and Ji, X. and Wu, Z. and Zhu, Y. and others',2014,'Journal of Materials Chemistry A',
 '10.1039/C4TA00230J','https://pubs.rsc.org/en/content/articlelanding/2014/ta/c4ta00230j',
 'publisher abstract and institutional primary manuscript','Na3V2(PO4)3 NASICON',
 'first-principles occupation/path exploration and solution-based carbothermal synthesis',
 'source-specific Na-site occupations; experimental Na half-cells',
 'Multiple connected Na routes motivate a network description rather than choosing a single lowest path.',
 'Do not treat path energy scans or published geometry sketches as locally verified converged NEB structures.')
paper('Bui2015','NVP','Hybrid functional study of the NASICON-type Na3V2(PO4)3: crystal and electronic structures, and polaron-Na vacancy complex diffusion',
 'Bui, K. M. and Dinh, V. A. and Okada, S. and Ohno, T.',2015,'Physical Chemistry Chemical Physics',
 '10.1039/C5CP05323D','https://pubs.rsc.org/en/content/articlelanding/2015/cp/c5cp05323d/unauth',
 'publisher abstract with explicit barrier values','Na3V2(PO4)3; vacancy bound to a neighboring V polaron',
 'HSE06; comparative GGA+U calculations',
 'polaron-vacancy model; exact supercell/concentration not verified from abstract',
 'Preferred intralayer/interlayer activation barriers are 0.353/0.513 eV; electron localization accompanies Na-vacancy motion.',
 'These literature barriers are context only; no local endpoint/path correspondence or new target admission.')
paper('Wang2022','NVP','Phase stability and sodium-vacancy orderings in a NaSICON electrode',
 'Wang, Z. and Park, S. and Deng, Z. and others',2022,'Journal of Materials Chemistry A',
 '10.1039/D1TA09249A','https://sai-mat-group.github.io/pdfs/papers/wang-jmca-2021.pdf',
 'author-hosted primary manuscript','NaxV2(PO4)3; Na/vacancy and V-charge orderings',
 'first-principles thermodynamics and finite-temperature composition/phase analysis',
 'composition-dependent states; computational phase diagram; experimental voltage context near 298 K',
 'Na ordering and associated symmetry lowering make average NASICON symmetry an incomplete definition of a diffusion state.',
 'An equilibrium phase diagram is not a kinetic rate network; published free-energy parameters are not adopted here.')
paper('Yang2022','NVP','Poly(vinylalcohol) assisted sol-gel fabrication of porous carbon network-Na3V2(PO4)3 composites cathode for enhanced kinetics in sodium ion batteries',
 'Yang, J. and Choi, D. and Kim, K. S. and Kim, D. U. and Kim, J.',2022,'Polymers',
 '10.3390/polym14010149','https://www.mdpi.com/2073-4360/14/1/149',
 'primary full text; sections 2.3/3 and Figure 4','R-3c NVP/C and porous-network NVP/C composites',
 'SEM/TEM, XRD, BET, GITT; sol-gel/carbon network',
 'room temperature, 2.7-4.0 V versus Na; GITT 0.05 C/20 min pulse/2 h rest; 80:10:10 electrode',
 'Discharge GITT ranges are 3.5e-14-3.4e-11 cm2/s for NVP/C and 3.8e-13-7.23e-11 for porous NVP/C; porous particles 30-100 nm.',
 'Apparent chemical diffusion depends on SOC, two-phase fitting and composite geometry; no reconstructed 3D pore/CBD volume is available locally.')
paper('Jian2013','NVP','Superior electrochemical performance and storage mechanism of Na3V2(PO4)3 cathode for room-temperature sodium-ion batteries',
 'Jian, Z. and others',2013,'Advanced Energy Materials','10.1002/aenm.201200558',
 'https://advanced.onlinelibrary.wiley.com/doi/abs/10.1002/aenm.201200558','publisher abstract/title metadata',
 'Na3V2(PO4)3 cathode','synthesis and electrochemical storage mechanism','room-temperature battery operation',
 'Independent experimental cathode evidence complements the source-specific computational studies.',
 'No unobserved diffusion number, crystal coordinates or processing details are extracted from the limited preview.')
paper('Wang2021NAMP','NAMP','Experimental and theoretical investigation of Na4MnAl(PO4)3 cathode material for sodium-ion batteries',
 'Wang, Q. and Ling, C. and Li, J. and Gao, H. and Wang, Z. and Jin, H.',2021,'Chemical Engineering Journal',
 '10.1016/j.cej.2021.130680','https://www.sciencedirect.com/science/article/abs/pii/S138589472102266X',
 'publisher abstract and methods preview','Na4MnAl(PO4)3; paper prints R-32 with number 155; source dataset says R32',
 'sol-gel/carbon coating; diffraction; electrochemistry/GITT and DFT',
 'three Na sites and Na1-Na2-Na3 proposed route; exact source reconstruction unverified',
 'Published cathode-family evidence exists, but the local source atoms have incompatible P:O stoichiometry.',
 'Do not repair atom counts or assume a corrected barrier. Reconstruct exact original structures before reuse.')
paper('Zheng2018','NMO','Na2MnO3 as cathode materials for Na ion batteries: from first-principles investigations',
 'Zheng, L. and Wang, H. and Luo, M. and others',2018,'Solid State Ionics',
 '10.1016/j.ssi.2018.02.039','https://www.sciencedirect.com/science/article/abs/pii/S0167273818300237',
 'publisher abstract/preview','layered Na2MnO3','first-principles structure/electronic/migration analysis',
 'theoretical source conditions; experimental comparator mentioned but not independently traced here',
 'Useful sodium-rich oxide computation reserve.',
 'A theoretical cathode claim alone does not establish exact-phase synthesis or durable cycling.')
paper('Lin2017','LVP;NVO','Comparison of the polymorphs of VOPO4 as multi-electron cathodes for rechargeable alkali-ion batteries',
 'Lin, Y. C. and Hidalgo, M. F. V. and Chu, I. H. and Chernova, N. A. and Whittingham, M. S. and Ong, S. P.',2017,'Journal of Materials Chemistry A',
 '10.1039/C7TA04558A','https://pubs.rsc.org/en/content/articlelanding/2017/ta/c7ta04558a',
 'publisher abstract and author-hosted manuscript','alphaI, beta and epsilon AxVOPO4; A=Li or Na',
 'first-principles phase, electronic and migration analysis plus electrochemical characterization',
 'multiple alkali fillings and polymorphs in one coordinated study',
 'Opposite Li/Na kinetic trends among polymorphs make this a useful future within-paper controlled comparison.',
 'Most current rows share publication dependence; they cannot be randomly split into independent family validation sets.')
paper('Hoang2014','LMO','Understanding the electronic and ionic conduction and lithium over-stoichiometry in LiMn2O4 spinel',
 'Hoang, K.',2014,'Journal of Materials Chemistry A','10.1039/C4TA04116J',
 'https://pubs.rsc.org/en/content/articlelanding/2014/ta/c4ta04116j','publisher abstract',
 'spinel LiMn2O4','HSE screened-hybrid defect thermodynamics and migration',
 'vacancy/interstitialcy and polaron mechanisms; defect chemical potentials',
 'Distinct electronic and ionic defect mechanisms make spinel a valuable reserve beyond the selected five.',
 'Local review-derived scalar records are not automatically linked to this primary work.')
paper('Christensen2025','NFP_M','Structural origin of disorder-induced ion conduction in NaFePO4 cathode materials',
 'Christensen and others',2025,'Journal of Materials Chemistry A','10.1039/D5TA02295A',
 'https://pubs.rsc.org/en/content/articlelanding/2025/ta/d5ta02295a','publisher abstract and author manuscript lead',
 'disordered/glassy NaFePO4 versus crystalline maricite','published ACE potential and molecular dynamics',
 'disorder-dependent structures; not a local training or simulation task',
 'Amorphous activation is a distinct material state rather than proof of rapid crystalline-maricite diffusion.',
 'Published MLIP/MD evidence remains a separate quantity and fidelity; no network or potential is trained here.')
paper('LiTraj2025','all','Benchmarking machine learning models for predicting lithium ion migration',
 'Dembitskiy, A. D. and Humonen, I. S. and Eremin, R. A. and Aksyonov, D. A. and Fedotov, S. S. and Budennyy, S. A.',
 2025,'npj Computational Materials','10.1038/s41524-025-01571-z','https://www.nature.com/articles/s41524-025-01571-z',
 'publisher indexed full text; raw data already local','diverse Li-containing crystals, not cathode-only',
 'BVSE/percolation, DFT-NEB and ML benchmark','PBE without spin; differs from MP spin/Hubbard treatments',
 'Separate path and percolation targets; carrier populations and correlation remain necessary for conductivity.',
 'Published 876 versus local 867 DFT material IDs remains unresolved. Original paired and large-index BVSE labels are not substituted.')
paper('Chen2017','LMSO','Structural transformations in Li2MnSiO4: evidence that a Li intercalation material can reversibly cycle through a disordered phase',
 'Chen, Q. and Xiao, P. and Pei, Y. and Song, Y. and Xu, C. Y. and Zhen, L. and Henkelman, G.',2017,'Journal of Materials Chemistry A',
 '10.1039/C7TA03049E','https://pubs.rsc.org/en/content/articlelanding/2017/ta/c7ta03049e',
 'publisher abstract and author-hosted manuscript lead','LMSO during lithiation/delithiation; disordered and oxygen-deficient states',
 'DFT structural transformations with supporting cycling/XRD experiments','charging-cutoff dependence; source-specific structural states',
 'Reversible structural disorder and irreversible oxygen-loss degradation are distinct processes.',
 'The local Chen-linked scalar records have no archived target path; source-wide evidence does not qualify their exact saddle.')
paper('Zhang2015','LMSO','Ion diffusion mechanism in Pn NaxLi2-xMnSiO4',
 'Zhang, P. and Xu, Y. and Zheng, F. and Wu, S. Q. and Yang, Y. and Zhu, Z. Z.',2015,'CrystEngComm',
 '10.1039/C4CE02462A','https://pubs.rsc.org/en/content/articlelanding/2015/ce/c4ce02462a',
 'publisher citation metadata verified; full original study not accessed','title uses Pn; repository endpoints declare Pc',
 'source computational study; detailed original method not independently recovered in this checkpoint','composition/setting correspondence needs original structure/SI review',
 'The DOI identifies the source of four local LMSO scalar records.',
 'Pn/Pc may involve a setting transformation; title or symbol alone cannot certify either identity or inconsistency. Detailed mechanism not imported from secondary summaries.')
paper('Devi2025','all','A literature-derived dataset of migration barriers for quantifying ionic transport in battery materials',
 'Devi, R. and Balasubramanian, A. and Butler, K. T. and Sai Gautam, G.',2025,'Scientific Data',
 '10.1038/s41597-025-06196-x','https://pubmed.ncbi.nlm.nih.gov/41350532/',
 'original publication abstract via PubMed; PMC full text blocked by browser challenge','multi-ion electrodes and solid electrolytes',
 'literature-derived DFT-NEB scalar collection and reconstructed endpoints','publication describes 621 values; pinned local original snapshot contains 619 records',
 'Published data include different alkali fillings and structural families; endpoint files are not original NEB image archives.',
 '621-versus-619 version/count discrepancy remains unresolved; no two missing records are inferred or downloaded.')
paper('Canepa2017Review','LMO','Odyssey of multivalent cathode materials: open questions and future challenges',
 'Canepa, P. and Sai Gautam, G. and Hannah, D. C. and Malik, R. and others',2017,'Chemical Reviews',
 '10.1021/acs.chemrev.6b00614','https://pubs.acs.org/doi/10.1021/acs.chemrev.6b00614',
 'publisher review metadata and scope','multivalent cathode review; source of local LiMn2O4 comparison records',
 'secondary synthesis of experimental and computational work','not an original LiMn2O4 calculation protocol',
 'Retained solely to expose secondary-source provenance of the local spinel records.',
 'Not used as primary scientific evidence; original path calculation must be traced separately.')
PAPERS[-1]['original_research']=False
paper('BIL2026','LFP;LCO;all','Battery imaging library: multi-length scale and multi-modal synchrotron and laboratory battery imaging data for all',
 'Vamvakeros and Docherty and others',2026,'Digital Discovery','10.1039/D6DD00321D',
 'https://spiral.imperial.ac.uk/server/api/core/bitstreams/c63388f2-f260-4183-b003-462d18f41467/content',
 'institutional primary manuscript and existing local scan catalogue','multi-chemistry electrode/cell images',
 'FAIR catalogue with original imaging modalities and dataset DOIs','scan/sample level; chemistry and spatial resolution differ',
 'Local catalogue has LFP and LCO leads; cell-scale or 2D scans are not automatically pore-resolved representative volumes.',
 'No new image volumes downloaded; no atomic-to-specimen transport linkage inferred.')

def work():
    records=pd.DataFrame(PAPERS)
    assert records.reference_id.is_unique and records.doi.str.lower().is_unique
    records.to_csv(OUT/'literature_evidence_registry.csv',index=False)
    bib=[]
    for r in records.itertuples():
        bib.append('@article{'+r.reference_id+',\n  title={'+r.title+'},\n  author={'+r.authors+'},\n  year={'+str(r.year)+'},\n  journal={'+r.journal+'},\n  doi={'+r.doi+'},\n  url={'+r.primary_url+'}\n}')
    (OUT/'literature_references.bib').write_text('\n\n'.join(bib)+'\n')
    # Explicit quantities and conditions; these rows are evidence, not ML labels.
    values=[
      ('LMSO','Liu2018','pristine LMSO composite','EIS/Warburg apparent chemical diffusivity',7.84e-17,7.84e-17,'cm2/s',None,'equation states 298.15 K; cells state 293.15 K','SOC not specified; pristine polymorph mixture','Table 2'),
      ('LMSO','Liu2018','3 wt% ITO-modified LMSO','EIS/Warburg apparent chemical diffusivity',3.67e-16,3.67e-16,'cm2/s',None,'equation states 298.15 K; cells state 293.15 K','SOC not specified; modified composite','Table 2'),
      ('LFP','Sugiyama2011','polycrystalline LiFePO4','local jump-model diffusivity from muSR',3.6e-10,3.6e-10,'cm2/s',300,'explicit 300 K','regular-site/interstitial jump assumption','publisher abstract'),
      ('LCO','Ohishi2022','operando LixCoO2 half-cell','local jump-model diffusivity from muSR',1e-12,1e-11,'cm2/s',300,'explicit 300 K','x approximately 0.9-0.2; charge/discharge','publisher abstract'),
      ('LCO','Uxa2023','near-stoichiometric polycrystalline LCO','tracer-diffusion activation enthalpy',.75,.75,'eV',None,'200-700 degrees C','about 70 nm grains; not an individual migration barrier','publisher abstract'),
      ('LCO','Uxa2023','near-stoichiometric LCO c-axis','tracer-diffusion activation enthalpy',.94,.94,'eV',None,'200-700 degrees C','direction-resolved tracer measurement','publisher abstract'),
      ('NVP','Yang2022','NVP/C','GITT apparent chemical diffusivity',3.5e-14,3.4e-11,'cm2/s',None,'room temperature; exact K not stated','discharge 2.7-4.0 V; 0.05 C,20 min pulse,2 h rest','section 3/Figure 4f'),
      ('NVP','Yang2022','porous NVP/C','GITT apparent chemical diffusivity',3.8e-13,7.23e-11,'cm2/s',None,'room temperature; exact K not stated','discharge 2.7-4.0 V; 0.05 C,20 min pulse,2 h rest','section 3/Figure 4f')]
    rows=[]
    for cid,key,sample,quantity,low,high,units,temp,temperature,conditions,locator in values:
        ref=records[records.reference_id==key].iloc[0]
        rows.append(dict(candidate_id=cid,reference_id=key,doi=ref.doi,sample=sample,quantity=quantity,value_low=low,value_high=high,
            units=units,temperature_K=temp,temperature_evidence=temperature,conditions=conditions,source_locator=locator,
            numerical_interpretation='reported point or observed range, not a confidence interval',
            ionic_conductivity_label=False,matched_local_atomistic_specimen=False,new_training_eligible=False))
    pd.DataFrame(rows).to_csv(OUT/'experimental_transport_evidence.csv',index=False)
    calculations=[
      dict(candidate_id='LMSO',reference_id='Jia2017',method='PBE+U CI-NEB',quantity='published directional migration-path step',values_eV='0.77;0.88;0.78;1.90',conditions='unstrained source configuration; 31 Li plus vacancy; distinct paths, not a distribution'),
      dict(candidate_id='NVP',reference_id='Bui2015',method='HSE06 polaron-vacancy complex',quantity='published migration activation barriers',values_eV='0.353;0.513',conditions='intralayer/interlayer preferred pathways; exact defect concentration unresolved in abstract')]
    for row in calculations:
        row.update(doi=records[records.reference_id==row['reference_id']].doi.item(),
            local_path_identity_verified=False,added_to_DFT_training=False,comparable_to_local_profile_range_without_review=False)
    pd.DataFrame(calculations).to_csv(OUT/'published_computational_transport_context.csv',index=False)
    gaps=[dict(candidate_id='NFP_O',reference_id='Zhu2013',quantity='GITT/EIS/CV chemical diffusivity',status='primary measurements identified; absolute curve not digitized',missing='SOC-resolved values, uncertainty and precise temperature'),
        dict(candidate_id='LFP',reference_id='Amin2008',quantity='ionic conductivity; electronic conductivity; chemical diffusion',status='primary separate-carrier measurements identified; abstract/preview accessible',missing='numerical tables, full temperature/orientation/contacts and blocking conditions')]
    pd.DataFrame(gaps).to_csv(OUT/'experimental_evidence_gaps.csv',index=False)
    dump('literature_research_log.json',dict(research_date_local='2026-12-04',primary_references=int(records.original_research.sum()),total_references=len(records),
        selected_systems=['LMSO','LFP','LCO','NFP_O','NVP'],source_types='original publisher pages; author/institutional manuscripts; primary abstracts',
        access_limits='Several RSC/Elsevier/Nature direct opens failed; publisher-indexed search extracts and author manuscripts were used where accessible. Registry records each evidence scope. No paywall bypass, inferred table entries or copied articles.',
        excluded_leads='Secondary reviews were discovery aids only; no future-issue-only 2027 lead admitted.',
        new_dataset_payload_downloads=0,new_physical_calculations=0,new_model_training=0,
        number_of_search_calls='Recorded in conversation tool history; not reconstructed as an invented count',
        curation_note='Evidence was researched during CP22K; rerunning this offline export does not refresh the literature. All numerical rows remain outside ML targets.'))

OUTPUTS=['literature_evidence_registry.csv','literature_references.bib','experimental_transport_evidence.csv',
 'published_computational_transport_context.csv','experimental_evidence_gaps.csv','literature_research_log.json']
if __name__=='__main__':stage('03_literature_curation',[Path(__file__),OUT/'common.py'],OUTPUTS,work,force='--force' in sys.argv)
