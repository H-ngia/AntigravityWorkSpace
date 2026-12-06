# Citation Context Verification Standard (`/hallucheck` v2.0.0)

## 1. Eight Canonical Citation Support Statuses
For every `(Claim, Reference, Evidence)` tuple, evaluate:
1. `source_exists` (`True` / `False` / `Unknown`)
2. `source_relevant` (`True` / `False` / `Unknown`)
3. `supports_claim` (`True` / `Partially` / `Indirectly` / `False` / `Contradicts` / `Unknown`)

Assign one of the **8 support classifications**:
- `DIRECT_SUPPORT` — source evidence explicitly and directly substantiates the claim, conditions, and numerical quantities.
- `PARTIAL_SUPPORT` — source supports topic/method or one clause of a compound claim, while specific figures or secondary clauses remain unconfirmed.
- `INDIRECT_SUPPORT` — source supports a prerequisite principle or related regime without testing the exact claimed configuration.
- `CONTEXT_MISMATCH` — source exists and is in the broader field, but operates under different conditions, models, fluids, or numerical ranges than claimed.
- `MISREPRESENTED` — source is cited in a distorted modality or polarity (e.g., CFD/wind-tunnel presented as sea-trial measurement, hypothesis stated as proven fact, correlation turned into causation).
- `CONTRADICTED` — source data or direction of trend explicitly contradicts the manuscript claim.
- `UNSUPPORTED` — source is fabricated, orphan (missing from bibliography), or topically unrelated to the claim.
- `UNVERIFIABLE` — source exists or may exist, but full-text/abstract is inaccessible to confirm support.

## 2. Ten Citation Misuse Patterns Checked
1. `wrong_sentence_attachment` — citation points to unrelated domain/topic.
2. `partial_compound_clause_support` — compound claim with multi-clause assertion where source covers only a subset.
3. `operating_condition_mismatch` — different advance ratio $J$, Reynolds number, RPM, or fluid medium (air vs seawater).
4. `numerical_range_mismatch` — claim asserts values outside the source's validated range or contradicts source metrics.
5. `methodology_model_mismatch` — potential flow / BEMT / RANS / DNS / experiment conflated.
6. `hypothesis_presented_as_fact` — tentative or proposed mechanism ("may suggest") stated as established law.
7. `correlation_as_causation` — statistical/empirical association framed as direct causal proof.
8. `scope_overgeneralization` — single-geometry or restricted-regime result claimed as universally valid.
9. `secondary_source_misattribution` — historical or prior-study equation credited to wrong author.
10. `unsupported_conclusion` — concluding leap not justified by the cited source evidence.
