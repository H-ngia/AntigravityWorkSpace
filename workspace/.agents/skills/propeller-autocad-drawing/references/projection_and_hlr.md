# 3D to 2D Orthographic Projection and Hidden Line Removal (HLR)

## 1. Principles of Exact B-Rep HLR Projection

Traditional mesh renderers rasterize 3D triangles into 2D pixels, which destroys analytic CAD curves, dimensions, and centerlines. In contrast, **Exact B-Rep Hidden Line Removal (HLR)** operates mathematically on the analytic Boundary Representation (solids, NURBS surfaces, cylinders, cones, planes) to compute exact 2D projection curves.

The core engine is OpenCASCADE's `HLRBRep_Algo` and `HLRBRep_HLRToShape` (exposed in Python via `cadquery-ocp` / `OCP`).

---

## 2. The Seven Essential Edge Compound Classes

A critical defect in basic HLR implementations is only extracting `VCompound` (visible sharp) and `HCompound` (hidden sharp). For rounded marine propellers, cylinders, hubs, and hydrofoils, surfaces meet tangentially without sharp crease edges. If smooth outlines are ignored, cylindrical hubs and blade leading/trailing edges disappear!

`HLRBRep_HLRToShape` classifies projected curves into 7 distinct compounds:

```
                  ┌── VCompound()         [Sharp crease visible edges]
                  ├── OutLineVCompound()  [Silhouette visible contours - CRITICAL for hubs & blades]
  VISIBLE (SOLID) ├── Rg1LineVCompound()  [Smooth tangent G1 visible edges - fillets]
                  └── RgNLineVCompound()  [Sewn surface boundary edges]

                  ┌── HCompound()         [Sharp crease hidden edges]
  HIDDEN (DASHED) ├── OutLineHCompound()  [Silhouette hidden contours - internal hub bore]
                  └── Rg1LineHCompound()  [Smooth tangent G1 hidden edges]
```

### 2.1 Extraction Rule
- **Visible Curves**: Union of `VCompound`, `OutLineVCompound`, `Rg1LineVCompound`, and `RgNLineVCompound` $\to$ routed to CAD Layer `VISIBLE` (continuous line, weight 0.50mm).
- **Hidden Curves**: Union of `HCompound`, `OutLineHCompound`, and `Rg1LineHCompound` $\to$ routed to CAD Layer `HIDDEN` (dashed line, weight 0.25mm).

---

## 3. Projection Cameras & Vector Alignment

Orthographic projection projects rays along parallel lines perpendicular to a view plane:

$$\text{Projector} = \text{HLRAlgo\_Projector}(\text{gp\_Ax2}(\text{Origin}, \vec{N}_{\text{view}}, \vec{X}_{\text{sheet}}))$$

### 3.1 Standard Marine Propeller Projections (Shaft Axis along Z)

Assuming PROPCON standard frame:
- Propeller shaft axis = $Z$
- Blade reference radial station = $X$
- Transverse axis = $Y$

| Projection View | View Direction ($\vec{N}$) | Sheet Horizontal ($\vec{X}$) | Sheet Coordinates | Propeller Feature Displayed |
|---|---|---|---|---|
| **Transverse / Front View** (Hình chiếu chính) | $(0, 0, 1)$ or $(0, -1, 0)$ depending on shaft setup | $(1, 0, 0)$ | Sheet $X = X_w$, Sheet $Y = Y_w$ | Projected blade outline, blade count $Z$, skew curve, tip clearance circle |
| **Axial / Side View** (Hình chiếu cạnh / mặt cắt trục) | $(0, -1, 0)$ or $(1, 0, 0)$ | $(0, 0, 1)$ | Sheet $X = Z_w$, Sheet $Y = X_w$ | Hub length, shaft bore taper 1:10, keyway, blade rake angle, nut thread |
| **Top / Plan View** (Hình chiếu bằng) | $(0, 1, 0)$ | $(1, 0, 0)$ | Sheet $X = X_w$, Sheet $Y = -Z_w$ | Blade overhang, transverse profile alignment |

---

## 4. Curve Classification & Discretization

Projected edges are extracted via `BRepAdaptor_Curve`:
1. `GeomAbs_Line`: Extracted as direct 2D line segment `((x1, y1), (x2, y2))`. Filter degenerate segments where $\Delta L < 10^{-6}\text{ mm}$.
2. `GeomAbs_Circle`: If full circle (span $\approx 2\pi$), extracted as analytic circle `((cx, cy), radius)`. If partial arc, discretized into smooth arc polyline.
3. `GeomAbs_BSplineCurve` / `GeomAbs_BezierCurve` / `GeomAbs_Ellipse`: Discretized into adaptive line segments (48–64 samples) or converted to native DXF Splines.

---

## 5. Marine Propeller Special Projections

Unlike generic prismatic parts, a marine propeller technical drawing requires two non-standard CAD projections:

1. **Expanded Blade Projection (Hình chiếu khai triển / mặt trải)**:
   - Formed by unrolling cylindrical cylindrical sections at radius $r_i$ into a flat plane.
   - Plots the true expanded chord length $c(r_i)$ and hydrofoil camber profiles.
2. **Casting Pitch Triangle (Tam giác đúc)**:
   - A specialized technical projection required by shipyards and foundries.
   - Constructed at a reference radius $R_m$ (typically $R_m = 1.05 \text{ to } 1.10 R$):
     - Horizontal base: $L_m = \frac{2\pi R_m \theta}{360^\circ}$
     - Vertical height: $H_m = \frac{P \theta}{360^\circ}$
     - Hypotenuse: Guide rail angle for the helical sweeps of the molding sweep blade.
