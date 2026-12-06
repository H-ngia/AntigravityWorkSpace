# Cross-Source Contradiction, CFD Integrity & Quality Control (`/hallucheck` v2.0.0)

## 1. Seven Cross-Source & Intra-Document Contradiction Classes
1. `direct_contradiction` — opposite qualitative conclusions or opposing claims between sections or sources.
2. `numerical_inconsistency` — same quantity/metric under identical operating conditions reported with conflicting values across text, tables, abstract, or conclusion.
3. `scope_inconsistency` — abstract/introduction states a narrower/wider geometric or operating envelope than methodology/conclusion.
4. `methodological_inconsistency` — claimed setup conflicts with actual solver/turbulence/experimental configuration described elsewhere.
5. `temporal_inconsistency` — anachronistic timeline or conflicting publication/historical dates.
6. `terminological_inconsistency` — conflicting definitions or symbols for identical variables.
7. `apparent_contradiction_requiring_context` — differing numeric values explained by distinct operating conditions (e.g., different `RPM`, `J`, mesh density, or fluid); investigated BEFORE assigning severity.

## 2. Context-Before-Severity Rule
Differing numbers in a technical paper (e.g., thrust at $300\text{ RPM}$ vs $7400\text{ RPM}$, or $J=0.4$ vs $J=0.8$) are **NOT** contradictions when operating conditions differ. `contradiction_detector.py` extracts condition tokens (`J=...`, `RPM`, `m/s`, `Re=`) and avoids false contradiction alarms when conditions diverge.

## 3. CFD 13-Point Integrity Audit
Audits marine/aerospace CFD manuscripts across:
1. Geometry definition & tolerances
2. Computational domain sizing (upstream/downstream/far-field)
3. Boundary conditions (inlet velocity, outlet pressure, wall treatment, MRF/sliding mesh)
4. Mesh methodology (poly-hexcore, structured, boundary-layer $y^+$)
5. Mesh / grid independence (GCI, coarse/medium/fine refinement)
6. Solver settings (steady vs transient, pressure-velocity coupling, discretization)
7. Turbulence model specification ($k$-$\omega$ SST, RANS, LES, etc.)
8. Physical models (cavitation, multiphase VOF, fluid properties $\rho, \mu$)
9. Convergence criteria (residual thresholds — explicitly distinguishing **Verification** from **Validation**)
10. Experimental validation data comparison ($T, Q, K_T, K_Q, \eta_0$ against towing tank/wind tunnel)
11. Numerical uncertainty quantification
12. Stated limitations
13. Result interpretation (no ungrounded physical-accuracy claims from residuals alone)

## 4. Independent Quality Control
- Deterministic checks handle metadata, DOI API resolution, arithmetic recomputation, and symbolic equations.
- No verification process may certify a claim without stored evidence (`evidence_records`) and JSON Schema validation (`schema_validator.py`).
- Prior audit records in `audit_store.sqlite` / `audit_records.jsonl` are never silently overwritten.
