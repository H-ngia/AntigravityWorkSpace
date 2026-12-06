# Methods

- **Lexical Similarity:** Normalized exact substring matching, word 5-gram containment/Jaccard, Winnowing (`k=25, window=4`) Blake2b fingerprinting, and `SequenceMatcher` fuzzy ratio.
- **Semantic Similarity:** Local TF-IDF/term-frequency cosine similarity with an optional dense embedding adapter (`embed_fn`).
- **Overlap Classification:** Separates `FORMULA_OVERLAP`, `COMMON_ACADEMIC_PHRASE`, `TECHNICAL_DEFINITION`, and `PROPER_QUOTATION` from `DIRECT_COPYING`, `PARAPHRASED_OVERLAP`, `SELF_OVERLAP`, and `UNCERTAIN`.
- **Citation Verification:** Regex DOI extraction + Crossref Works API resolution + retraction metadata inspection + in-text citation key linking.
- **AI Writing Review:** Paragraph-level sentence length variance, TTR, formulaic transition detection, and optional external detector adapter.
