# DXF and DWG Automation Workflow

## 1. DXF Architecture & ezdxf Patterns

DXF (Drawing Exchange Format) files are structured in standardized sections:
1. `HEADER`: Drawing variables (`$INSUNITS`, `$LUNITS`, `$EXTMIN`, `$EXTMAX`, `$DIMSTYLE`).
2. `CLASSES`: Custom C++ object definitions.
3. `TABLES`: Definitions of `LAYER`, `LTYPE`, `STYLE` (text), `VIEW`, `UCS`, `VPORT`, `DIMSTYLE`.
4. `BLOCKS`: Reusable block geometry (`BLOCK` definition entities).
5. `ENTITIES`: Primary drawing entities in Model Space and Paper Space layouts.
6. `OBJECTS`: Non-graphical objects (dictionaries, layouts, groups).

### 1.1 ezdxf Modern API Initialization Pattern
```python
import ezdxf
from ezdxf import units

# 1. Initialize drawing with R2010 format (broadest compatibility)
doc = ezdxf.new("R2010", setup=True)
doc.header['$INSUNITS'] = units.MM  # 4 = Millimeters
doc.header['$MEASUREMENT'] = 1      # Metric hatch & linetypes

# 2. Add standardized layers
layers = doc.layers
layers.add("VISIBLE", color=7, lineweight=50)            # White/Black, 0.50mm
layers.add("HIDDEN", color=8, linetype="DASHED", lineweight=25)   # Gray, 0.25mm
layers.add("CENTER", color=1, linetype="CENTER", lineweight=18)   # Red, 0.18mm
layers.add("DIMENSIONS", color=3, lineweight=18)         # Green, 0.18mm
layers.add("ANNOTATIONS", color=7, lineweight=25)        # White/Black, 0.25mm
layers.add("TITLEBLOCK", color=7, lineweight=70)         # White/Black, 0.70mm
layers.add("HATCH", color=9, lineweight=13)              # Light gray, 0.13mm
layers.add("SECTIONS", color=4, lineweight=35)           # Cyan, 0.35mm

# 3. Access modelspace
msp = doc.modelspace()
```

---

## 2. DXF Version Standards & Compatibility

| DXF Version Code | Release Name | AutoCAD Compatibility | Characteristics | Recommendation |
|---|---|---|---|---|
| `AC1009` | R12 | AutoCAD 12 to 2026+ | Simplest structure, no layouts, lines & text only | Legacy export only |
| `AC1015` | R2000 | AutoCAD 2000 to 2026+ | Adds true Lineweights, Layouts, Plot styles | Safe fallback |
| `AC1024` | R2010 | AutoCAD 2010 to 2026+ | Stable, compact, universal across all modern CAD | **Standard Default** |
| `AC1027` | R2013 | AutoCAD 2013 to 2026+ | Enhanced spline support | Suitable for modern CAD |
| `AC1032` | R2018 | AutoCAD 2018 to 2026+ | Latest native DWG format for 2018–2026 | Used for native DWG |

---

## 3. Headless Native DWG Compilation via accoreconsole

AutoCAD's `accoreconsole.exe` can convert a generated DXF into an authentic, compressed, native `.dwg` file in headless background mode:

### 3.1 Conversion Command Line
```powershell
& "C:\Program Files\Autodesk\AutoCAD 2026\accoreconsole.exe" /i "input.dxf" /s "convert.scr"
```

### 3.2 AutoLISP Script Formulation (`convert.scr`)
Crucial technical rule: In AutoCAD 2026, `SAVEAS` prompts for decimal precision when exporting DXF, but when saving DWG with a year keyword, it requires explicit version syntax:
```lisp
(vl-load-com)
(setvar "FILEDIA" 0)
(setvar "CMDDIA" 0)
(setvar "SECURELOAD" 0)
(command "_.ZOOM" "_E")
(command "_.SAVEAS" "2018" "output.dwg")
(command "_.QUIT")
```

---

## 4. Headless Automated PDF Plotting

To produce a production-grade PDF drawing directly from AutoCAD:
```lisp
(command "-PLOT"
  "Y"                          ; Detailed plot configuration?
  ""                           ; Enter layout name (blank = Model)
  "DWG To PDF.pc3"             ; Output device
  "ISO A2 (420.00 x 594.00 MM)"; Paper size
  "M"                          ; Paper units: Millimeters
  "L"                          ; Orientation: Landscape
  "N"                          ; Plot upside down? No
  "E"                          ; Plot area: Extents
  "F"                          ; Plot scale: Fit (or "1=2.5")
  "C"                          ; Plot offset: Center
  "Y"                          ; Plot with plot styles? Yes
  "monochrome.ctb"             ; Plot style table
  "Y"                          ; Plot with lineweights? Yes
  "N"                          ; Shade plot setting
  "output_drawing.pdf"         ; Output PDF file name
  "Y"                          ; Save changes to page setup? Yes
  "Y"                          ; Proceed with plot? Yes
)
```

---

## 5. DXF Verification & Auditing Checklist

Before passing any DXF to production or plotting:
1. **Entity count**: Ensure all entities were written and no geometry was silently dropped.
2. **Layer classification**: Ensure zero entities reside on layer `0` or `Defpoints`.
3. **Bounding extents**: Ensure modelspace extents match the expected physical diameter and hub dimensions.
4. **Degenerate entities**: Ensure no zero-length lines ($L < 10^{-6}$) or collapsed circles ($r < 10^{-6}$).
5. **Units verification**: Verify `$INSUNITS` is 4 (mm).
