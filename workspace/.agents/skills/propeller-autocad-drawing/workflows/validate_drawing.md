# Workflow: Auditing and Validating a CAD Drawing

## 1. Objective
Execute a comprehensive 5-level quality audit on a 2D DXF/DWG drawing to verify syntactic validity, geometric integrity, CAD standard compliance, layout sanity, and engineering correctness.

---

## 2. Validation Execution

Run the standalone validator tool:
```bash
python .agents/skills/propeller-autocad-drawing/scripts/cad_validate.py \
  --input "path/to/drawing.dxf" \
  --profile ".agents/skills/propeller-autocad-drawing/profiles/vn_ship_prop_classic_1.json" \
  --report "scratch/validation_report.json"
```

---

## 3. Five-Level Audit Procedure

### Level 1: Syntactic Check
- Verify file opens cleanly via `ezdxf.readfile()`.
- Check DXF version header (`$ACADVER`).
- Check file termination (`EOF` marker).

### Level 2: Geometry Health Check
- Scan for degenerate lines: segments where $\text{length} < 10^{-6}\text{ mm}$.
- Scan for infinite or `NaN` coordinate values.
- Check loop closure on blade outlines and hub contours.
- Detect overlapping or duplicate lines.

### Level 3: CAD Standard Check
- Count entities on layer `0` (must be 0).
- Count entities on `Defpoints` (must be 0).
- Verify standard layers exist: `VISIBLE`, `HIDDEN`, `CENTER`, `DIMENSIONS`, `ANNOTATIONS`, `HATCH`, `TITLEBLOCK`.
- Check lineweight and linetype assignments.

### Level 4: Sheet Layout & Boundary Check
- Check total modelspace extents against sheet border:
  $$\begin{cases}
  X_{\text{min}} \ge X_{\text{border\_min}} + \text{margin} \\
  X_{\text{max}} \le X_{\text{border\_max}} - \text{margin} \\
  Y_{\text{min}} \ge Y_{\text{border\_min}} + \text{margin} \\
  Y_{\text{max}} \le Y_{\text{border\_max}} - \text{margin}
  \end{cases}$$
- Check minimum text height ($\ge 2.5\text{ mm}$ for notes, $\ge 3.5\text{ mm}$ for headings).
- Check that views have at least $30\text{ mm}$ clearance between their bounding boxes.

### Level 5: Engineering Criteria Check
- Verify propeller diameter matches design value ($D \pm 0.5\text{ mm}$).
- Verify hub bore taper equals $1:10 \pm 0.001$.
- Verify presence of Principal Parameters Table.
- Verify presence of Blade Section Offsets Table.
- Verify presence of Casting Pitch Triangle.
- Verify presence of Title Block and Technical Notes.

---

## 4. Audit Reporting Format
The validation script outputs a structured JSON report and human-readable terminal summary:
- `status`: `PASS`, `PASS_WITH_WARNINGS`, or `FAIL`.
- `critical_errors`: List of fatal issues that block manufacturing.
- `warnings`: Cosmetic or minor layout discrepancies.
- `metrics`: Entity counts, layer distribution, dimensions found.
