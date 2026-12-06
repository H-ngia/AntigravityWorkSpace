# Drawing Validation, Quality Gate, and Auditing Standards

## 1. Five-Level Quality Gate Architecture

Validating a generated CAD drawing requires distinguishing between five progressive criteria:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   CAD DRAWING FIVE-LEVEL QUALITY GATE                  │
├─────────────────┬──────────────────────────────────────────────────────┤
│ LEVEL 1         │ SYNTACTIC VALIDITY                                   │
│                 │ - File parses without syntax errors                  │
│                 │ - Valid DXF/DWG headers, tables, entity blocks       │
│                 │ - Readable by ezdxf, LibreCAD, AutoCAD               │
├─────────────────┼──────────────────────────────────────────────────────┤
│ LEVEL 2         │ GEOMETRIC INTEGRITY                                  │
│                 │ - No degenerate entities (lines with length < 1e-6)   │
│                 │ - No NaN or infinite coordinates                     │
│                 │ - Blade and hub boundary contours are strictly closed │
│                 │ - Arc start/end angles within [0, 360] degrees       │
├─────────────────┼──────────────────────────────────────────────────────┤
│ LEVEL 3         │ CAD STANDARDS COMPLIANCE                             │
│                 │ - Zero entities left on Layer "0" or "Defpoints"     │
│                 │ - Layer naming conforms to standard schema           │
│                 │ - Lineweights, linetypes, colors correctly assigned  │
│                 │ - Text style uses standard font (Romans, Arial)      │
├─────────────────┼──────────────────────────────────────────────────────┤
│ LEVEL 4         │ VISUAL & LAYOUT SANITY                               │
│                 │ - All geometry bounded within sheet border           │
│                 │ - Minimum 30mm clearance between projection views    │
│                 │ - Text annotations do not collide with geometry      │
│                 │ - Minimum printed text height >= 2.5 mm              │
├─────────────────┼──────────────────────────────────────────────────────┤
│ LEVEL 5         │ ENGINEERING & MANUFACTURING CORRECTNESS              │
│                 │ - Hub taper matches specification (1:10)             │
│                 │ - Drawn diameter matches hydrodynamic model (Ø D)    │
│                 │ - Blade section coordinates match design table       │
│                 │ - Rotation direction arrow matches engine rotation   │
│                 │ - ISO 484 manufacturing class tolerance stated       │
└─────────────────┴──────────────────────────────────────────────────────┘
```

---

## 2. Automated Validation Checklist & Thresholds

| Rule ID | Check Name | Target Criterion | Fail Condition | Severity |
|---|---|---|---|---|
| `VAL-SYN-01` | DXF Parse Test | `ezdxf.readfile()` returns without error | Parse exception | CRITICAL |
| `VAL-GEO-01` | Degenerate Lines | Segment length $\Delta L \ge 0.001\text{ mm}$ | $\Delta L < 10^{-6}\text{ mm}$ | WARNING |
| `VAL-GEO-02` | Closed Contours | End point equals start point ($\Delta \le 0.01\text{ mm}$) | Unclosed blade or hub boundary | ERROR |
| `VAL-GEO-03` | Valid Coordinates | All coordinates are finite numbers | `NaN`, `+Inf`, `-Inf` | CRITICAL |
| `VAL-STD-01` | Layer Cleanliness | Zero entities on `0` | Entities found on layer `0` | ERROR |
| `VAL-STD-02` | Dimension Style | Active dimstyle is `PROPCON_METRIC` | Missing or default dimstyle | WARNING |
| `VAL-LAY-01` | Sheet Bounds | Min/Max extents inside $(X_{\text{border}}, Y_{\text{border}})$ | Geometry outside sheet margins | CRITICAL |
| `VAL-LAY-02` | Text Legibility | Text height $\ge 2.5\text{ mm}$ | Text height $< 1.8\text{ mm}$ | WARNING |
| `VAL-ENG-01` | Propeller Diameter | Extents equal specified diameter $\pm 0.5\text{ mm}$ | Diameter mismatch | CRITICAL |
| `VAL-ENG-02` | Hub Taper Ratio | Bore slope equals $1:10 \pm 0.001$ | Taper angle wrong | CRITICAL |

---

## 3. Common CAD Generation Defects & Automatic Repair Procedures

### 3.1 Unclosed Blade Contours
- **Cause**: Discretized hydrofoil points have a gap between trailing edge suction side and pressure side.
- **Repair**: If gap $< 0.5\text{ mm}$, insert a trailing edge blunt line or rounded arc connecting the endpoints.

### 3.2 Overlapping / Duplicate Entities
- **Cause**: HLR projector returning coincident visible lines from adjoining planar faces.
- **Repair**: Spatial hashing with tolerance $10^{-4}\text{ mm}$; discard identical segment pairs.

### 3.3 Text Collisions with Dimension Lines
- **Cause**: Fixed coordinate text placement on varying propeller scales.
- **Repair**: Bounding box intersection check; offset leader line radially away from blade edge.
