# Workflow: Inspecting an Existing Drawing

## 1. Objective
Analyze an unfamiliar 2D CAD drawing (`.dxf`, `.dwg`, or `.pdf`) to extract layer structure, drawing scale, entity counts, dimensions, bounding extents, title block information, and identify drawing conventions.

---

## 2. Execution Steps

### Step 1: File Format Detection
- If `.dxf`: Use `scripts/cad_inspect.py` (ezdxf-based fast structural overview).
- If `.dwg`: Run headless accoreconsole extraction script to convert to DXF or extract summary.
- If `.pdf`: Use `scripts/pdf_drawing_extractor.py` (vector extraction + RapidOCR text parsing).

### Step 2: Extract Drawing Structure
Run the inspection tool:
```bash
python .agents/skills/propeller-autocad-drawing/scripts/cad_inspect.py --input "path/to/drawing.dxf"
```

The tool reports:
1. DXF format version (`AC1024`, `AC1032`, etc.).
2. Units (`$INSUNITS`: 4 = mm).
3. Layers table with colors, linetypes, lineweights, and entity count per layer.
4. Total entity tally grouped by entity type (`LINE`, `CIRCLE`, `SPLINE`, `DIMENSION`, etc.).
5. Modelspace bounding extents: `[min_x, min_y]` to `[max_x, max_y]`.
6. Defined blocks and block references (`INSERT`).

### Step 3: Analyze Drawing Layout and Views
1. Detect whether geometry is in Model Space (`TILEMODE = 1`) or Paper Space (`TILEMODE = 0`).
2. Identify primary view clusters (Transverse View, Axial Section View, Blade Section Columns).
3. Identify Title Block location (typically bottom right).
4. Identify Data Tables (Principal Parameters, Section Offsets, Casting Triangle).

### Step 4: Extract Engineering Annotations
1. Scan for propeller diameter callout ($\phi D$ or $R = \dots$).
2. Scan for hub bore taper (`1:10` or `@1:10`).
3. Scan for rotation direction ("Quay phải" / "Quay trái").
4. Extract text in title block and technical notes.

### Step 5: Report Findings
Generate a concise inspection summary distinguishing:
- **Directly measured facts** (layer names, coordinates, entity counts, extents).
- **Extracted text & dimensions** (diameter, pitch, scale, notes).
- **Inferred or unverified assumptions** (standard compliance, missing tolerances).
