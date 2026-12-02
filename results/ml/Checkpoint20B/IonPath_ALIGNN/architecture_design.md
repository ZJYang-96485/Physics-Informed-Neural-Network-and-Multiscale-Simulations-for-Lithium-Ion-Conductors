# IonPath-ALIGNN: implemented scope and next design

## Working independent predictor

For each independently supplied endpoint s, the fixed published encoder Fθ returns node vectors H_s∈R^(N_s×256). All backbone parameters are frozen and batch-normalization statistics stay in evaluation mode. Define global g_s=mean_i H_s[i] and migrating-site local ℓ_s=H_s[m]. The mover m is identified from the existing verified path audit; it is never inferred from a target peak or force.

The implemented endpoint representation is

z=[(g₀+g₁)/2, g₁−g₀, (ℓ₀+ℓ₁)/2, ℓ₁−ℓ₀]∈R^1024.

For each training partition only, fit coordinate standardization and PCA with q=min(8,N_train−1). The standalone frozen-neural probe predicts Ê=b+wᵀPCA(z), with Ridge penalty10 and equal-group sample weights. This is a pretrained neural representation with a fitted linear barrier readout, not a fully fine-tuned migration neural network. It remains independently executable without the tabular model.

The hybrid model receives the physical19 descriptors concatenated with the q principal components, at most27 inputs. Its fixed X2 model uses120 depth-two trees. PCA is refitted in every inner/outer training partition; neither labels nor held-out structures fit those transformations.

## Ordered pathway experiment

Where cells, atom correspondence and a unique periodic image are verified, five target-independent snapshots use f_i(t)=f_i(0)+t[Δf_i+n_i], t∈{0,.25,.5,.75,1}. Integer n_i minimize ||(Δf_i+n_i)A|| through certified triclinic image search. Cell differences and ambiguous mover images block interpolation. A minimum interatomic separation below0.5Å blocks the coarse synthetic path; passing this guard is not evidence of a physically relaxed or collision-free continuous NEB path.

Ordered z_path=vec([g_t,ℓ_t] for increasing t)∈R^2560 preserves an explicit sequence axis before training-only PCA. It is evaluated only on the44 eligible records with endpoint controls on exactly the same population and restricted splits. No actual DFT intermediate image is used.

## Physics-informed scope

The current physical content is invariant geometry, known mover/endpoints, local coordination, and explicit descriptor definitions. The tabular model does not enforce an exact transport law; the frozen probe does not solve a governing differential equation. Negative raw predictions are flagged, not silently clipped. Neither model is a PINN, a diffusion model, a conductivity predictor, or an automatic pathway finder.

## Subsequent supervised extension, conditional on independent data

First verify more independent frameworks and consistent directional barrier labels. Then test a small migrating-ion readout on frozen node embeddings before unfreezing the last convolutional block. Compare against the present frozen probe under nested paper/framework holds. Explicit ordered-path encoders or learnable local pooling must earn their complexity through matched-population tests. Do not use a barrier-fine-tuned backbone whose training set overlaps the holdout. If barrier-supervised embeddings are introduced, generate them by cross-fitting within every outer training partition.

Paired directional labels could later support site/saddle energy parameterization E_a(i→j)=E‡_ij−E_i and E_a(j→i)=E‡_ij−E_j, with symmetric saddle energy and E_a≥0 when justified by the accepted endpoint minima. Current unpaired reported Em labels do not support imposing that constraint. No detailed-balance or transport-parameter fit was performed here.

Our contributions are the tested mover-conditioned probe, explicit target-independent ordered representation, physical-feature fusion, and separated structural/source validation. The encoder, pretrained weights and generic MODEL-4 attention are published foundations; originality beyond this adaptation requires a broader literature review and independent validation.
