# Four-Axis Scientific Equation Integrity Protocol (`/hallucheck` v2.0.0)

Every mathematical or physical equation extracted from a manuscript is evaluated across **four independent axes** (`equation_audit.py`):

1. **Mathematical Correctness:**
   - Symbolic equivalence and dimensional homogeneity across LHS and RHS.
   - Canonical dimensionless definitions checked automatically:
     - $K_T = \frac{T}{\rho n^2 D^4}$ ($[1]$)
     - $K_Q = \frac{Q}{\rho n^2 D^5}$ ($[1]$)
     - $\eta_0 = \frac{J}{2\pi}\frac{K_T}{K_Q}$ ($[1]$)
     - $J = \frac{V_A}{n D}$ ($[1]$)
     - Cavitation number $\sigma = \frac{p_\infty - p_v}{\frac{1}{2}\rho V_{\text{ref}}^2}$ and Pressure coefficient $C_p = \frac{p - p_\infty}{\frac{1}{2}\rho V_{\text{ref}}^2}$
   - Variable/symbol completeness check: verify whether key symbols ($T, Q, \rho, n, D, J, V_A$) appearing in equations are defined in surrounding manuscript prose/nomenclature.

2. **Correct Attribution:**
   - Check author/year attribution when cited alongside an equation (e.g., prevent attributing Glauert 1935 BEMT equations to Bernoulli or unrelated sources).

3. **Physical Validity:**
   - Check unit consistency (SI vs mixed units, e.g., RPM vs rps $n$, mm vs m $D$, kN vs N) and physical bounds (e.g., real efficiency checks, cavitation assumptions).

4. **Applicability to Stated Case:**
   - Check whether steady/inviscid/open-water formulations are applied appropriately (e.g., flagging invalid application of inviscid formulas to viscous separation without stated corrections or missing applicability assumptions).
