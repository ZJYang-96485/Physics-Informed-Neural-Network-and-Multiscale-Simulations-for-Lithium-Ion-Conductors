# Frozen predictive screening

**143 actual scalar predictions, 25 existing paths/proposals, 8 nominal systems; seven are in the final fifteen.** The additional system is LiNiPO4, an explicit reserve control. No target images/energies or conductivity labels are supplied as predictor features.

| candidate_id   |   available_paths |   actual_prediction_rows |   actual_predicted_paths | actual_inference_executed   | explanation                                                                                             |
|:---------------|------------------:|-------------------------:|-------------------------:|:----------------------------|:--------------------------------------------------------------------------------------------------------|
| LMSO           |                14 |                       88 |                       14 | True                        | verified existing path inputs; domain/model quality still separate                                      |
| LFP            |                 2 |                        4 |                        2 | True                        | verified existing path inputs; domain/model quality still separate                                      |
| LCO            |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |
| LMO            |                 1 |                        2 |                        1 | True                        | verified existing path inputs; domain/model quality still separate                                      |
| LNMO           |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |
| LMP            |                 2 |                        4 |                        2 | True                        | verified existing path inputs; domain/model quality still separate                                      |
| LFSO           |                 2 |                        4 |                        2 | True                        | verified existing path inputs; domain/model quality still separate                                      |
| LFPP           |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |
| LFSF           |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |
| LFPOF          |                 1 |                       13 |                        1 | True                        | verified existing path inputs; domain/model quality still separate                                      |
| NMC811         |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |
| NFP_O          |                 1 |                        2 |                        1 | True                        | verified existing path inputs; domain/model quality still separate                                      |
| NVP            |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |
| NFPP           |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |
| NTMO           |                 0 |                        0 |                        0 | False                       | No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient |

The registry distinguishes three pipelines: legacy CP21 Task A predicts heterogeneous source-reported Em; CP22D B predicts nonspin-PBE sampled-profile range from structural inputs; C predicts the same range with the original exact paired BVSE input. These output contracts are never averaged together. A separate CP21 C all-data neural baseline is seen-record inference, not an OOF comparison.

For a frozen neural model, \(h=f_{\theta_0}(\mathcal S)\), \(z=P_{saved}S_{saved}h\), and \(\hat E=g_{\phi_0}(z,x)\). Published encoder, scaler/PCA and readout parameters remain fixed. A uses its original signed endpoint difference; B/C use saved symmetric endpoint features and their original edge/bank inputs. XGBoost uses its saved feature list and native booster. No preprocessing or model is refitted.

NAMP inputs and all unresolved unique-mover records are suppressed. Legacy A's historical training includes three NAMP anomalies, so its new numbers are explicitly diagnostic. The old model’s narrow output spread does not establish physical equivalence or a useful selection ranking. The valid NaFePO4 query uses a Li/Na legacy model; it is not Li-only B/C transfer to Na.

Source B/C queries use the saved outer fold that excludes their coordinate blocking group, with three retained seeds. Four LMSO proposals reuse CP22I's qualified requests and source-verified geometry; endpoints remain unrelaxed and no target is fabricated. 108 replay checks reproduce saved D/I predictions within 2 × 10⁻⁵ eV. New outputs and original raw model values are retained in [the prediction table](candidate_predictions_per_model_seed.csv).

Domain classes are **IN_DOMAIN_EXPLORATORY**, **LIMITED_DOMAIN**, **OUT_OF_DOMAIN**, and **UNSUPPORTED**. The first three classify actual outputs; unavailable material/model rows remain unsupported. Existing training-range and saved projected-coordinate envelopes diagnose support without fitting a new threshold or calibration. Seed standard deviation and model disagreement are heuristic diagnostics, not confidence intervals. Head-training overlap, nominal-material mapping, host composition, source publication, and unresolved encoder-pretraining overlap are distinct fields.

The [four-proposal descriptor contrast](prospective_descriptor_prediction_contrast.csv) links existing LMSO feature variation to frozen outputs. It does not perturb synthetic structures or claim causation. Differences between B/C and XGBoost/neural results preserve disagreements and input/fidelity differences; they are not a new fitted ensemble.

The seven archived development paths support the limited same-target diagnostic below; three seeds do not create 21 independent samples. These selected paths are not a new benchmark, full model leaderboard or external cathode test.

| task   | family   |   paths |   candidate_systems |   MAE_eV |   RMSE_eV |   bias_eV |
|:-------|:---------|--------:|--------------------:|---------:|----------:|----------:|
| B      | AIGINN   |       7 |                   3 |   0.2268 |    0.2734 | -0.2178   |
| B      | XGBoost  |       7 |                   3 |   0.2026 |    0.2866 | -0.04454  |
| C      | AIGINN   |       7 |                   3 |   0.2647 |    0.322  | -0.007256 |
| C      | XGBoost  |       7 |                   3 |   0.2851 |    0.3545 |  0.02296  |

No new exact external path match was established. Experimental/MD diffusivity, ionic conductivity, transport activation enthalpy and unmatched published directional barriers receive no profile-energy error. The [compatibility audit](literature_prediction_compatibility.csv) and [published-barrier audit](published_barrier_prediction_compatibility.csv) document why. Archived GP nominal intervals remain tied to their original records; they are not transferred to new candidates.
