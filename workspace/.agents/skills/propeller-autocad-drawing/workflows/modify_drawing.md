# Workflow: Modifying an Existing Drawing

## 1. Objective
Safely alter, update, or repair an existing CAD drawing (e.g., update dimensions, rename layers, add notes, replace title block fields, repair unclosed curves) while strictly preserving drawing integrity.

---

## 2. Safety Rules Before Modification
1. **Never overwrite original file**: Always copy the source file to a timestamped backup before modification:
   ```powershell
   Copy-Item "drawing.dxf" "drawing.dxf.bak"
   ```
2. **Inspect before edit**: Run `cad_inspect.py` to understand the existing entities and layers.
3. **Save to designated output**: Write the modified drawing to a separate output path.

---

## 3. Modification Scenarios and Execution

### Scenario A: Batch Layer & Property Updates
To reassign entities from legacy layers (e.g., layer `0` or custom names) to standard layers:
```python
import ezdxf

doc = ezdxf.readfile("input.dxf")
msp = doc.modelspace()

# Move entities on '0' to 'VISIBLE'
for entity in msp.query('*[layer=="0"]'):
    entity.dxf.layer = "VISIBLE"

doc.saveas("output_repaired.dxf")
```

### Scenario B: Updating Title Block or Parameter Table
To update title block fields (e.g. ship name, scale, date, designer):
1. Query text entities within the title block bounding box.
2. Update text content while preserving position, font, height, and alignment.
3. Re-save drawing.

### Scenario C: Adding Dimensions and Annotations
1. Use `msp.add_linear_dim()` or `msp.add_aligned_dim()` with `dimstyle="PROPCON_METRIC"`.
2. Ensure dimension witness lines do not overlap geometry lines.
3. Place dimension text centered above the dimension line.

### Scenario D: Repairing Broken / Disconnected Contours
1. Identify loose segments at blade leading edge or trailing edge.
2. If endpoint gap is within tolerance ($\le 0.5\text{ mm}$), insert connecting line or extend curve to close loop.
3. Convert disconnected lines into a single closed `LWPOLYLINE`.

---

## 4. Post-Modification Audit
Always re-run `cad_validate.py` on the modified output to ensure:
- Zero syntactic errors.
- Clean layer structure.
- No accidental coordinate shifts.
