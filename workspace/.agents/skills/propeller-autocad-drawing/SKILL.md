---
name: propeller-autocad-drawing
description: Convert 3D marine propeller models into professional 2D engineering drawings (DXF/DWG/PDF), inspect CAD files, execute AutoCAD automation via accoreconsole/COM, apply naval architecture drawing standards (TCVN, ISO 484), and assist with CAD geometry and drafting.
---

# Propeller AutoCAD & 2D Technical Drawing Skill

A specialized AI CAD skill for PROPCON that establishes an engineering drawing environment for marine propellers.

## 1. Core Capabilities

1. **3D-to-2D Exact B-Rep Projection**:
   - Converts 3D STEP models into 2D orthographic projections using OpenCASCADE Hidden Line Removal (HLR) via `cadquery-ocp`.
   - Extracts all 7 edge compound classes (creases, silhouettes, tangent transitions, hidden lines) so cylindrical hubs and blade contours are preserved.
2. **Native AutoCAD & DXF Automation**:
   - Fast headless in-process DXF generation and manipulation via `ezdxf`.
   - Headless native DWG compilation and PDF plotting via AutoCAD's `accoreconsole.exe` (AutoCAD 2026/2024).
   - Interactive live AutoCAD session support via COM (`win32com.client`).
3. **Marine Propeller Shipbuilding Standards**:
   - Implements classical Vietnamese and international shipyard drawing conventions (TCVN, ISO 484-1/2, ISO 128).
   - Generates Transverse View, Axial Section View (Hub & Rake), Blade Section Offsets Table, Principal Parameters Table ("THÔNG SỐ CHỦ YẾU"), and Casting Pitch Triangle ("TAM GIÁC ĐÚC").
4. **Drawing Inspection & 5-Level Quality Gate**:
   - Fast inspection of layers, entities, blocks, and extents.
   - Comprehensive quality gate checking syntax, geometry health, CAD standards, layout bounds, and engineering parameters.
5. **AI AutoCAD Assistant**:
   - Diagnoses drawing errors, explains CAD operations, guides drafting workflows, and performs safe, non-destructive drawing modifications.

---

## 2. Directory Structure & Modular References

```
.agents/skills/propeller-autocad-drawing/
├── SKILL.md                          # This skill entry point and guide
├── profiles/                         # Configurable drawing profiles
│   ├── vn_ship_prop_classic_1.json   # Vietnamese classical shipyard standard (cv01-Model)
│   └── iso_prop_standard.json        # International ISO 484 drawing profile
├── references/                       # Modular reference knowledge base
│   ├── autocad_fundamentals.md       # WCS/UCS, entities, sysvars, accoreconsole, COM
│   ├── cad_geometry.md               # 3D helical math, pitch angles, rake, skew, cylindrical frames
│   ├── dxf_dwg_workflow.md           # ezdxf patterns, DWG compilation, headless plotting
│   ├── projection_and_hlr.md         # OpenCASCADE HLR, 7 compound classes, cameras
│   ├── engineering_drawing.md        # ISO 128, TCVN, line hierarchy, sheet sizes, scales
│   ├── dimensioning.md               # Propeller callouts, taper 1:10, tolerances, surface finish
│   ├── layout_and_titleblock.md      # Sheet layout zones, title block, parameter tables
│   ├── propeller_drawing.md          # Propeller drawing anatomy & drafting sequence
│   └── drawing_validation.md         # 5-level quality gate and automated audit rules
├── workflows/                        # Step-by-step operational workflows
│   ├── inspect_drawing.md            # Inspect unfamiliar DXF/DWG/PDF drawings
│   ├── create_drawing.md             # End-to-end 3D-to-2D drawing generation
│   ├── modify_drawing.md             # Safe, non-destructive drawing editing
│   └── validate_drawing.md           # Automated auditing and quality gate execution
└── scripts/                          # Reusable Python automation tools
    ├── cad_inspect.py                # Fast DXF structural inspector
    ├── cad_validate.py               # 5-level drawing validator
    ├── hlr_projector.py              # OpenCASCADE HLR projection engine
    ├── propeller_drawing_builder.py  # Parametric DXF drawing assembler
    ├── autocad_accore_runner.py      # Headless AutoCAD accoreconsole driver
    └── pdf_drawing_extractor.py      # PDF drawing vector & OCR table extractor
```

---

## 3. How the AI Acts as an AutoCAD Assistant

When the user asks CAD or drafting questions:
1. **Explain CAD Operations**: Refer to [autocad_fundamentals.md](file:///g:/My%20Drive/PROPCON2.5/.agents/skills/propeller-autocad-drawing/references/autocad_fundamentals.md) for exact command names, system variables (`FILEDIA`, `CMDDIA`, `SECURELOAD`, `INSUNITS`), and command-line syntax.
2. **Diagnose Drawing Defects**: Use [cad_validate.py](file:///g:/My%20Drive/PROPCON2.5/.agents/skills/propeller-autocad-drawing/scripts/cad_validate.py) or refer to [drawing_validation.md](file:///g:/My%20Drive/PROPCON2.5/.agents/skills/propeller-autocad-drawing/references/drawing_validation.md) to explain degenerate lines, unclosed contours, or entities on layer `0`.
3. **Inspect Existing Files**: Run [cad_inspect.py](file:///g:/My%20Drive/PROPCON2.5/.agents/skills/propeller-autocad-drawing/scripts/cad_inspect.py) to report exact layer names, bounding box dimensions, and entity counts rather than guessing.
4. **Modify Drawings**: Follow [modify_drawing.md](file:///g:/My%20Drive/PROPCON2.5/.agents/skills/propeller-autocad-drawing/workflows/modify_drawing.md) — always create a `.bak` backup first, preserve original geometries, and save to a dedicated output folder.
5. **Naval Architecture Principles**: Refer to [propeller_drawing.md](file:///g:/My%20Drive/PROPCON2.5/.agents/skills/propeller-autocad-drawing/references/propeller_drawing.md) for hub taper conventions (`1:10`), casting pitch triangle construction, and blade coordinate tables.

---

## 4. Quick Command Reference

```bash
# 1. Inspect a DXF drawing
python .agents/skills/propeller-autocad-drawing/scripts/cad_inspect.py --input "drawing.dxf"

# 2. Audit & Validate a drawing against profile
python .agents/skills/propeller-autocad-drawing/scripts/cad_validate.py \
  --input "drawing.dxf" \
  --profile ".agents/skills/propeller-autocad-drawing/profiles/vn_ship_prop_classic_1.json"

# 3. Project 3D STEP to 2D HLR curves
python .agents/skills/propeller-autocad-drawing/scripts/hlr_projector.py \
  --step "Result/STEP/propeller.step" \
  --output-json "scratch/projections.json"

# 4. Assemble complete 2D drawing DXF
python .agents/skills/propeller-autocad-drawing/scripts/propeller_drawing_builder.py \
  --profile ".agents/skills/propeller-autocad-drawing/profiles/vn_ship_prop_classic_1.json" \
  --projections "scratch/projections.json" \
  --output "Result/CAD/propeller_drawing.dxf"

# 5. Compile DXF to native DWG and plot to PDF via AutoCAD accoreconsole
python .agents/skills/propeller-autocad-drawing/scripts/autocad_accore_runner.py \
  --input "Result/CAD/propeller_drawing.dxf" \
  --output-dwg "Result/CAD/propeller_drawing.dwg" \
  --plot-pdf "Result/CAD/propeller_drawing.pdf"
```
