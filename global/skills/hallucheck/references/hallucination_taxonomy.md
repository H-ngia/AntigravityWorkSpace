# Hallucination Taxonomy (Categories A–G, `/hallucheck` v2.0.0)

Every detected finding in `/hallucheck` v2.0.0 is mapped to one of seven canonical categories:

## Category A — Reference Hallucination
- Fabricated paper / non-existent record
- Fabricated author list
- Fabricated or invalid DOI (`404` across Handle/Crossref/OpenAlex)
- Fabricated journal / venue
- Incorrect publication details (year, volume, pages, publisher mismatch, incomplete metadata)

## Category B — Citation Hallucination
- Wrong citation attribution / orphan citation
- Source does not support claim (`UNSUPPORTED`)
- Citation points to unrelated evidence (`CONTEXT_MISMATCH`)
- Citation context is misrepresented (`MISREPRESENTED` / `CONTRADICTED`)

## Category C — Content Hallucination
- Invented scientific fact
- Invented historical fact (e.g., author/year misattribution)
- Unsupported mechanism
- Unsupported causal relationship
- Unsupported generalization (`overgeneralization`)

## Category D — Numerical Hallucination
- Invented measurement
- Invented performance metric ($K_T, K_Q, \eta_0$ arithmetic mismatch)
- Invented experimental result
- Invented comparison or unit-conversion discrepancy
- Spurious precision / invented statistical significance

## Category E — Mathematical Hallucination
- Invented / dimensionally erroneous equation ($K_T, K_Q, J, \eta_0$)
- Incorrect derivation
- Incorrect equation attribution
- Missing assumptions or undefined variables
- Invalid mathematical transformation

## Category F — Methodological Hallucination
- Invented experimental procedure
- Invented simulation settings
- Invented verification / missing mesh or iterative disclosure
- Invented validation (confusing residual convergence with experimental validation)
- Invented benchmark

## Category G — Interpretation Hallucination
- Overclaiming
- Misrepresentation (e.g., CFD simulation presented as experimental sea trial)
- Scope expansion beyond tested cases
- Confusion between hypothesis and fact
- Confusion between correlation and causation
