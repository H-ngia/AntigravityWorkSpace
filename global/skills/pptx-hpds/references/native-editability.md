# Strict Native Editability Standard
- **Allowed:** Native textboxes, vector shapes, grouped vector decorative textures (`<p:grpSp>`), editable Excel-backed charts (`<c:chart>`), native tables (`<a:tbl>`), connectors (`<p:cxnSp>`), and bounded independent image assets (`<p:pic>`).
- **Prohibited:** One-slide-one-image, full-slide rasterization, PDF-to-image slide exports, flattened typography.
- **Verification:** Must pass `validators/editability_validator.py` with `verdict == "PASS"`.
