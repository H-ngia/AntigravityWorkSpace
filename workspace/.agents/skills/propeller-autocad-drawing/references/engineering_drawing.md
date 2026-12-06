# Engineering Drawing Principles and Shipbuilding Standards

## 1. Governing Standards

Marine propeller technical drawings conform to the following standards:
- **ISO 128**: Technical drawings — General principles of presentation (views, sections, lines).
- **ISO 129-1**: Technical drawings — Indication of dimensions and tolerances.
- **ISO 484-1 / ISO 484-2**: Shipbuilding — Ship screw propellers — Tolerances on manufacturing (Class S, Class I, Class II, Class III).
- **TCVN 8-20:2002**: Technical drawings — General principles of presentation (Vietnam National Standard).
- **TCVN 3824:1983**: Shipbuilding technical drawings — Marine propeller drafting conventions.

---

## 2. Standard Line Types and Hierarchy

| Line Type (ISO 128) | Appearance | Standard Lineweight | CAD Layer | Engineering Function |
|---|---|---|---|---|
| **Continuous Thick** (Type A) | ──────────── | 0.50 – 0.70 mm | `VISIBLE` | Visible outlines, section cut profiles, drawing border |
| **Continuous Thin** (Type B) | ──────────── | 0.18 – 0.25 mm | `DIMENSIONS`, `HATCH`, `LEADERS` | Dimension lines, extension lines, hatching, leader arrows, grid |
| **Dashed Medium** (Type E/F) | ─ ─ ─ ─ ─ ─  | 0.25 – 0.35 mm | `HIDDEN` | Hidden edges, internal contours, counterbores |
| **Long Dash-Dot Thin** (Type G) | ─── · ─── ·  | 0.18 – 0.25 mm | `CENTER` | Shaft centerlines, pitch reference circles, symmetry axes |
| **Long Dash-Double Dot Thin** (Type K) | ─── · · ───  | 0.18 – 0.25 mm | `PHANTOM` | Adjacent parts, extreme blade sweep envelope, sweep guide |
| **Continuous Freehand / Zigzag** (Type C/D)| ───/\/\/\─── | 0.18 – 0.25 mm | `BREAK` | Long shaft breaks, partial section limits |

---

## 3. Projection Systems: First Angle vs Third Angle

### 3.1 First Angle Projection (ISO / European / Vietnamese Standard)
- Symbol: Truncated cone with small circle on right.
- Arrangement:
  - Top View placed **below** Front View.
  - Left View placed **to the right** of Front View.
  - Right View placed **to the left** of Front View.

### 3.2 Third Angle Projection (US / Japanese Standard)
- Symbol: Truncated cone with small circle on left.
- Arrangement:
  - Top View placed **above** Front View.
  - Right View placed **to the right** of Front View.

> **Propeller Drawing Convention**: Many classical shipyard drawings (including `cv01-Model (1).pdf`) use a functional compound layout:
> - The **Transverse View** (showing blade contours and blade count) is placed prominently.
> - The **Axial Half-Section** (showing hub bore, keyway, and rake) is placed directly adjacent.
> - **Blade Sections** are placed in a stacked column or aligned beside each radial station ($0.2R$ to $0.9R$).

---

## 4. Sheet Sizes and Margins

| Sheet Size | Dimensions ($W \times H$, mm) | Binding Margin (Left) | Other Margins (Top, Right, Bottom) |
|---|---|---|---|
| **A0** | $1189 \times 841$ | 20 mm | 10 mm |
| **A1** | $841 \times 594$ | 20 mm | 10 mm |
| **A2** | $594 \times 420$ | 20 mm | 10 mm |
| **A3** | $420 \times 297$ | 20 mm | 10 mm |
| **A4** | $297 \times 210$ (Landscape) | 20 mm | 10 mm |

---

## 5. Drawing Scales

- Full scale: `1:1` (for small drone/UAV propellers, $D \le 300\text{ mm}$).
- Reduction scales for commercial propellers:
  - Recommended by ISO / TCVN: `1:2`, `1:2.5`, `1:5`, `1:10`, `1:20`, `1:25`.
  - In Reference `cv01-Model (1).pdf`:
    - Propeller assembly and views: Scale `1:2.5` ($D = 1350\text{ mm}$).
    - Casting Pitch Triangle: Scale `1:25`.
