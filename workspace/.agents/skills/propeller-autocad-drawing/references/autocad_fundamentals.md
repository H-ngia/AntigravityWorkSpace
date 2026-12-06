# AutoCAD Fundamentals for Propeller Drawing Automation

## 1. AutoCAD Architecture and Runtime Modes

AutoCAD operates across two primary execution modes:
1. **Interactive GUI Mode (`acad.exe`)**:
   - Standard graphical environment.
   - Supports COM automation (`AutoCAD.Application` via `win32com.client`).
   - Modal dialogs and active document context.
2. **Headless Batch Console (`accoreconsole.exe`)**:
   - Headless engine bundled with AutoCAD 2013+ (located in AutoCAD install root, e.g. `C:\Program Files\Autodesk\AutoCAD 2026\accoreconsole.exe`).
   - Fast startup (~0.3s), zero GUI overhead, isolated process per task.
   - Driven via command line switches (`/i <input_drawing>`, `/s <script_file>`, `/l <language>`).
   - Ideal for headless pipelines, automated DXF-to-DWG conversion, batch plotting, and running AutoLISP routines without user intervention.

---

## 2. Coordinate Systems

- **WCS (World Coordinate System)**: Fixed Cartesian coordinate system. All database coordinates for model geometry reference WCS by default.
- **UCS (User Coordinate System)**: Movable/rotatable Cartesian frame used during drafting or projection view alignment.
- **Model Space (MS)**: The 3D/2D unbounded design environment (`TILEMODE = 1`). In propeller manufacturing drawings, geometry is typically drafted at 1:1 scale (in millimeters) in Model Space.
- **Paper Space (PS / Layout)**: The 2D presentation sheet (`TILEMODE = 0`). Contains the drawing border, title block, viewports (`VIEWPORT` entity), general notes, and drawing revision blocks.
  - Scale relationship: $Scale = \frac{\text{Viewport Display Height}}{\text{Model World Height}}$.
  - Common propeller drawing scales: `1:1`, `1:2`, `1:2.5`, `1:5`, `1:10`, `1:20`, `1:25`.

---

## 3. Core CAD Entities & Database Representation

| Entity Type | DXF Code | Description | Propeller Drawing Application |
|---|---|---|---|
| `LINE` | `LINE` | 2-point segment (start, end) | Centerlines, hatch lines, border edges, dimension witness lines |
| `LWPOLYLINE` | `LWPOLYLINE` | 2D optimized polyline with vertices & bulge | Blade outline, hub section contours, title block boxes |
| `SPLINE` | `SPLINE` | Non-Uniform Rational B-Spline (NURBS) | Blade expanded contour, hydrofoil camber lines, skew curves |
| `CIRCLE` | `CIRCLE` | Center + radius | Bolt holes, hub bore, shaft diameter |
| `ARC` | `ARC` | Center + radius + start/end angles | Hub fillets, blade tip roundings, keyway corners |
| `ELLIPSE` | `ELLIPSE` | Center + major axis vector + ratio | Projected circular sections on angled blade pitch planes |
| `HATCH` | `HATCH` | Boundary path + pattern (e.g. `ANSI31`) | Hub cross-section hatching, blade solid section cut surfaces |
| `MTEXT` | `MTEXT` | Multiline formatted text | Technical notes, title block text, parameter table cells |
| `DIMENSION` | `DIMENSION` | Rotated, Aligned, Radial, Diametric, Angular | Blade chord, pitch, thickness, hub taper, hole PCD |
| `BLOCK` / `INSERT` | `INSERT` | Block definition reference with position/scale | Title block, surface roughness symbols ($\nabla$), projection symbol |

---

## 4. Key AutoCAD System Variables (SysVars)

Automation scripts must configure these critical system variables:

```lisp
(setvar "FILEDIA" 0)       ; Suppress file dialog boxes (forces CLI input)
(setvar "CMDDIA" 0)       ; Suppress command dialog boxes
(setvar "SECURELOAD" 0)   ; Allow loading AutoLISP scripts from working directories
(setvar "LUNITS" 2)       ; Linear units: Decimal
(setvar "LUPREC" 4)       ; Linear decimal precision: 4 places
(setvar "AUNITS" 0)       ; Angular units: Decimal degrees
(setvar "AUPREC" 2)       ; Angular precision: 2 places
(setvar "INSUNITS" 4)     ; Insertion units: 4 = Millimeters (6 = Meters)
(setvar "MEASUREMENT" 1)  ; Metric hatch patterns and linetypes (1 = Metric, 0 = Imperial)
(setvar "DIMSCALE" 1.0)   ; Overall dimension scale factor
(setvar "TEXTSIZE" 3.5)   ; Default text height for notes and annotations
```

---

## 5. Automation Mechanisms Comparison

| Mechanism | Speed | Licensing / Prerequisites | Capability | Best Use in PROPCON |
|---|---|---|---|---|
| **ezdxf (Python)** | ~5–50 ms | Pure Python (`pip install ezdxf`) | Full DXF R12–R2018 generation, entity creation, reading, auditing | Primary drawing generator & validator |
| **accoreconsole (AutoCAD)** | ~0.3–1.0 s | AutoCAD 2013+ installed on machine | Headless native DWG read/write, TrueType text rendering, real AutoCAD DIMENSIONs, PDF plotting | DWG compilation, plotting, final CAD validation |
| **COM Automation (pywin32)** | ~1.0–3.0 s | AutoCAD GUI running on Windows | Live interactive drafting, active viewport zoom, user feedback | Interactive AI CAD Assistant sessions |
| **AutoLISP Scripting** | In-process | Built into AutoCAD engine | Direct execution of low-level geometric and drafting routines | Complex geometric macros in accoreconsole |
