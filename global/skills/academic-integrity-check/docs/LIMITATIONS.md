# Limitations

1. **Not an Official Plagiarism Database:** Local-first design compares against user-supplied reference corpora; it does not have access to proprietary Turnitin/iThenticate/Crossref Similarity Check closed publisher databases.
2. **AI Writing Signals:** Rule-based stylometry is calibrated as `VALIDATED` for English (`en`) structural signals only; non-English languages (e.g., `vi`) are explicitly marked `NOT VALIDATED`. Never treat AI signals as proof of authorship.
3. **Network Mode:** External DOI lookup requires `--allow-network` and internet access; offline mode marks valid-syntax DOIs as `PARTIALLY_VERIFIED`.
