# Dimensioning and Annotation Standards for Marine Propellers

## 1. Marine Propeller Dimensioning Architecture

Dimensioning a marine propeller combines standard mechanical engineering dimensions (for machined hubs and shafts) with hydrodynamic curve annotations (for complex 3D twisted blades):

```
                        PROPELLER DRAWING DIMENSIONS
                                     │
           ┌─────────────────────────┴─────────────────────────┐
           ▼                                                   ▼
   MACHINED HUB DIMENSIONS                             BLADE & HYDRODYNAMIC
   - Bore diameter & taper (1:10)                      - Propeller Diameter (Ø D)
   - Hub outer diameters (Ø d1, Ø d2)                  - Pitch distribution (P or H/D)
   - Hub axial length (L)                              - Blade rake (i_G or axial offset)
   - Keyway width & depth (b x t)                      - Root fillet radius (R_root)
   - Hub bore recess / counterbore                     - Section chords c(r) & thickness t(r)
   - Thread, cap bolts (4xM10x25)                      - Rotation direction (Chieu quay phai/trai)
```

---

## 2. Standard Hub Dimension Callouts

### 2.1 Shaft Bore Taper Callout
- Standard notation: `Taper 1:10` or `@1:10` placed above the bore centerline with a conical taper slope symbol ($\triangleright$).
- Large bore diameter: e.g., $\phi 82$, small bore diameter: $\phi 60$.
- Axial bore length: e.g., $110\text{ mm}$.
- Bore recess length: $l_0 = (0.25 \text{ to } 0.3) L_{\text{hub}}$, depth $t = 1 \text{ to } 2\text{ mm}$.

### 2.2 Hub Keyway Dimensions
- Width: $b_{\text{key}}$ (tolerance standard ISO Js9 / P9).
- Depth in hub: $t_2$ measured from the top of the bore.
- Corner radii: $r_{\text{key}} \approx 0.5 \text{ to } 1.0\text{ mm}$.

### 2.3 Chamfers and Fillets
- Bore lead-in chamfer: `1x45°` or `2x45°`.
- Hub outer edge roundings: e.g., `R40`, `R54`.
- Blade root fillet: $R_{\text{root}} = (0.03 \text{ to } 0.04) D$ (e.g. For $D = 1350\text{ mm}$, $R_{\text{root}} \approx 40 \text{ to } 54\text{ mm}$).

---

## 3. Surface Roughness Symbols

In marine propeller drawings, surface finish is indicated according to two historical systems:

| Location | Classical Vietnamese / GOST Symbol | Modern ISO Symbol | Parameter | Value | Manufacturing Process |
|---|---|---|---|---|---|
| **Hub Taper Bore** | $\nabla 7$ | $\sqrt[\text{Ra 1.6}]{}$ | $Ra$ | $1.6\ \mu\text{m}$ | Precision turning / reaming / scraping to gauge |
| **Hub Front/Aft Faces** | $\nabla 5$ – $\nabla 6$ | $\sqrt[\text{Ra 3.2}]{}$ | $Ra$ | $3.2\ \mu\text{m}$ | Turned face |
| **Blade Surface (Class I)** | $\nabla 6$ – $\nabla 7$ | $\sqrt[\text{Ra 1.6}]{}$ | $Ra$ | $1.6\ \mu\text{m}$ | Hand ground / CNC milled / polished |
| **Blade Surface (Class II)** | $\nabla 5$ – $\nabla 6$ | $\sqrt[\text{Ra 3.2}]{}$ | $Ra$ | $3.2\ \mu\text{m}$ | Machine ground |
| **Unmachined Hub Fillet** | $\nabla 3$ – $\nabla 4$ | $\sqrt[\text{Ra 12.5}]{}$ | $Ra$ | $12.5\ \mu\text{m}$ | As-cast / rough ground |

---

## 4. Blade Section Offset Tables

Because blade sections are complex hydrofoils, they cannot be dimensioned solely with radius callouts. Instead, drawings provide a **Blade Section Coordinate Table (Bảng trị số tiết diện cánh)**:

### 4.1 Coordinate Structure
- **Station radii**: $r/R = 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9$ (and $0.95, 1.0$).
- **Maximum thickness location**: Distance from max thickness point $e_{\text{max}}$ to trailing edge and leading edge.
- **Percent stations**:
  - Trailing edge side: $100\%, 80\%, 60\%, 40\%, 20\%, e_{\text{max}}$.
  - Leading edge side: $e_{\text{max}}, 20\%, 40\%, 60\%, 80\%, 95\%, 100\%$.
- **Section parameters per radius**:
  - True chord length $b$ (or $c$)
  - Face pitch distance $H_i$ or pitch ratio $H_i/D$
  - Rake distance $z_R$
  - Maximum thickness $e_{\text{max}}$ (or $t_{\text{max}}$)

---

## 5. AutoCAD Dimension Style Specifications (`ezdxf` Setup)

```python
def configure_propeller_dimstyle(doc):
    dimstyles = doc.dimstyles
    ds = dimstyles.new("PROPCON_METRIC")
    ds.dxf.dimtxt = 2.5       # Text height 2.5mm
    ds.dxf.dimasz = 2.5       # Arrow size 2.5mm
    ds.dxf.dimexe = 1.25      # Extension line extension
    ds.dxf.dimexo = 0.625     # Extension line offset
    ds.dxf.dimclrd = 3        # Dimension line color (Green / thin)
    ds.dxf.dimclre = 3        # Extension line color
    ds.dxf.dimclrt = 7        # Text color (White/Black)
    ds.dxf.dimdec = 1         # 1 decimal place
    ds.dxf.dimdsep = ord('.') # Decimal separator
    return ds
```
