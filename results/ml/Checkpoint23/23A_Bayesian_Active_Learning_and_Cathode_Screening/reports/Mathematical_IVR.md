# Bayesian acquisition specification

Let \(f\) be a latent physical response modeled by a GP conditional on acquired labels \(\mathcal D\). Let \(R\) be a fixed, label-free evaluation reference and \(W=\operatorname{diag}(w_r)\) with \(w_r\ge0\) and \(\sum_r w_r=1\). The target of acquisition is the integrated posterior latent variance
\[
V(\mathcal D)=\operatorname{tr}\left(W C_{RR\mid\mathcal D}\right).
\]
For an observation batch \(A\) with \(y_A=f_A+\varepsilon_A\), assume the observation error has positive-semidefinite covariance \(R_A\) and is independent of the existing observation errors and latent GP. The set \(A\) may represent a temperature and branch curve, or a host with several path observations. Write \(C\) for the current posterior covariance of the latent GP. Then
\[
\begin{aligned}
C^+_{RR}&=C_{RR}-C_{RA}\left(C_{AA}+R_A\right)^{-1}C_{AR},\\
\mu^+_R&=\mu_R+C_{RA}\left(C_{AA}+R_A\right)^{-1}(y_A-\mu_A),\\
\Delta V(A)&=\operatorname{tr}\!\left[W C_{RA}\left(C_{AA}+R_A\right)^{-1}C_{AR}\right].
\end{aligned}
\]
For a scalar noisy observation \(a\) with variance \(\tau_a^2\), \(\Delta V(a)=\sum_r w_r C_{ra}^2/(C_{aa}+\tau_a^2)\). Hold the covariance assumptions and reference set fixed for a policy run. Given those assumptions, actual response values affect the posterior mean but the conditional change in variance is known before the query. Re-estimating hyperparameters after labels arrive would change the calculation. The reference objective uses latent variance. Predictive observation variance requires adding the appropriate measurement noise. Neither represents a validated model error interval for XGBoost or AIGINN.

## Reference, group dependence and cost

A group-balanced finite integral gives \(w_r=1/(G n_{g(r)})\), where \(G\) is the number of reference groups and \(n_{g(r)}\) counts their reference points. The row-weight sensitivity gives every reference point equal weight. An initial, randomly chosen disjoint training-domain reference subset stays fixed for each structural seed. The transport reference uses an equal curve-weight grid in the acquisition-only donor's observed temperature, branch and central Li-composition envelopes. Outer test rows, held test features and test labels are excluded from both references.

Noise in a candidate batch of size \(m\) uses \(\tau^2[(1-\rho)I_m+\rho\mathbf1\mathbf1^\top]\), with fixed standardized-scale variance \(\tau^2\) and \(\rho\in[0,1)\). Use separate batches for distinct prospective groups. Positive within-group \(\rho\) prevents repeated measurements of the same latent quantity from contributing independent noise information. Do not add scalar IVRs for a correlated group. For independent noise the joint batch equals serial conditioning with posterior covariance updated after each point. The representative limit and equicorrelation specify the numerical model, not an experimentally calibrated error process.

For an agreed cost \(c(A)>0\), \(\Delta V(A)/c(A)\) compares information per unit in that target. In the retrospective structural case, cost means the number of archived pathway labels in the acquired host. Future physical work requires separate estimates including endpoint reuse, convergence/retries and specimen overhead. The retrospective transport case uses unit curve cost. The acquisition score ranks benefit conditional on the modeling assumptions and says nothing directly about cross-target cost efficiency.

Rank with deterministic tie behavior over a stable pool ordering and random seeds recorded per fold. After each whole group, consume only its eligible archived labels. Save the ordered acquisitions and retrain the production family on the selected group labels. The GP and production model can rank data differently. That mismatch is a result rather than a numerical error. The prospective oracle produces a typed request with a null label.

## Numerical verification

Compute the update with a Cholesky factor of \(C_{AA}+R_A\). No dense matrix inverse is formed. Jitter is capped at \(10^{-8}\) of the larger of unit variance and the diagonal scale. Verify covariance symmetry, reference weights and nonnegative observation variance. The tests cover the scalar closed form, joint conditional covariance and mean, independent-noise equivalence to sequential updates, positive correlated noise and near-duplicate observations, multiple equal-sized candidate batches, row/group weighting, illegal reveals, cost correctness and seeded replay. Actual runs assert agreement between scored and realized IVR and no latent variance increase beyond numerical tolerance.

For exact variance, \(\Delta V(A)\ge0\) because it is a nonnegative weighted sum of squared Cholesky-solved cross-covariances. The full conditional matrix is PSD for a valid joint covariance and observation likelihood. Increase variance/noise sensitivity and reference weighting before promoting acquisition beyond this retrospective source. [Reference derivation](https://gaussianprocess.org/gpml/chapters/RW2.pdf) · [Active design criterion](https://doi.org/10.1613/jair.295)
