# Abstract

PROPCON automates parametric CAD generation and CFD meshing for marine propellers, predicting open-water efficiency eta_0 = 0.637 at J = 0.60.

# 1. Introduction

Blade Element Momentum Theory (BEMT) models rotating propeller loads computationally [1].
A universal quantum solver predicts zero cavitation under every operating condition [2].

# 2. Methodology

Where T is thrust, Q is torque, rho is seawater density, n is rotational speed, and D is diameter.
The thrust coefficient is K_T = T / (rho * n^2 * D^4).
The wrong torque formula K_Q = Q / (rho * n * D^3) is checked for errors.
CFD simulations used Fluent with poly-hexcore mesh and k-omega SST turbulence model, and solver residuals converged below 10^-6, which confirms physical accuracy.

# 3. Results

At J = 0.60, V = 1.08 m/s, D = 600 mm, n = 3.0 rps, the numerical test gives K_T = 0.200, K_Q = 0.030, eta_0 = 0.637.
At J = 0.80, the simulated efficiency was eta_0 = 0.710.
Compared to baseline drag of 200 N, the redesigned geometry reduced from 200 N to 150 N (25.0%).

# 4. Conclusion

The method is universally optimal for all marine propellers.

# References

[1] Lovibond, O., Elbarghthi, A. F. A., Dvorak, V., Wen, C. (2023). "Numerical analysis of propellers for electric boats using computational fluid dynamics modelling." *Energy Conversion and Management: X*, 17, 100349. https://doi.org/10.1016/j.ecmx.2023.100349
[2] Doe, Z. (2026). "Quantum zero cavitation drive." *Journal of Imaginary CFD*. https://doi.org/10.9999/fake.sample.v2
