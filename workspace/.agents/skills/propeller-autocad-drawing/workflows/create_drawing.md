# Workflow: Generating a New Propeller Technical Drawing

## 1. Objective
Generate a complete, production-grade 2D engineering drawing in `.dxf` (and optionally native `.dwg` / `.pdf`) from a 3D STEP solid or PROPCON hydrodynamic parameters.

---

## 2. Execution Steps

### Step 1: Select Drawing Profile
Choose the appropriate profile based on shipyard / manufacturing requirement:
- `profiles/vn_ship_prop_classic_1.json`: Classical Vietnamese shipbuilding drawing standard (A2/A3, Scale 1:2.5, Principal Parameters Table, Section Offsets Table, Casting Pitch Triangle, Taper 1:10).
- `profiles/iso_prop_standard.json`: Modern ISO 484 compliant drawing profile.

### Step 2: 3D-to-2D Projection via OpenCASCADE HLR
If starting from a 3D STEP model:
```bash
python .agents/skills/propeller-autocad-drawing/scripts/hlr_projector.py \
  --step "Result/STEP/propeller_model.step" \
  --output-json "scratch/projections.json"
```
The HLR projector extracts:
- Front View (Transverse projected blade contour).
- Side View (Hub profile, shaft bore, rake angle).
- Top View (Plan outline).
- 7 compound classes: visible sharp, silhouette, smooth, sewn, and hidden contours.

### Step 3: Parametric Drawing Assembly
Assemble views, sheet borders, tables, annotations, and title block into a DXF file:
```bash
python .agents/skills/propeller-autocad-drawing/scripts/propeller_drawing_builder.py \
  --profile ".agents/skills/propeller-autocad-drawing/profiles/vn_ship_prop_classic_1.json" \
  --projections "scratch/projections.json" \
  --output-dxf "Result/CAD/propeller_drawing.dxf"
```

The builder creates:
1. Sheet border and 20mm/10mm margins.
2. Formatted title block at bottom-right.
3. Standardized layers (`VISIBLE`, `HIDDEN`, `CENTER`, `DIMENSIONS`, `ANNOTATIONS`, `HATCH`, `TITLEBLOCK`).
4. Placed and scaled views with centerlines.
5. Principal Parameters Table ("THÔNG SỐ CHỦ YẾU").
6. Blade Section Offsets Table ("BẢNG TRỊ SỐ TIẾT DIỆN CÁNH").
7. Casting Pitch Triangle ("TAM GIÁC ĐÚC").
8. Standard technical notes.

### Step 4: Quality Gate Validation
Run automated 5-level validation:
```bash
python .agents/skills/propeller-autocad-drawing/scripts/cad_validate.py \
  --input "Result/CAD/propeller_drawing.dxf"
```

### Step 5: Native DWG Compilation & PDF Plotting (Optional)
If native AutoCAD DWG or plotted PDF is required:
```bash
python .agents/skills/propeller-autocad-drawing/scripts/autocad_accore_runner.py \
  --input-dxf "Result/CAD/propeller_drawing.dxf" \
  --output-dwg "Result/CAD/propeller_drawing.dwg" \
  --plot-pdf "Result/CAD/propeller_drawing.pdf"
```
