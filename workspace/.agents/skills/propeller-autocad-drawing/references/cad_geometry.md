# CAD Geometry and Transformations for Marine Propellers

## 1. Mathematical Coordinate Frames

A marine propeller geometry utilizes three interconnected reference systems:

### 1.1 Global Cartesian Frame $(X, Y, Z)$
- Origin $(0,0,0)$: Center of the propeller hub along the shaft axis.
- $Z$-axis: Propeller shaft centerline (pointing upstream / forward or downstream / aft depending on convention; PROPCON standard has shaft axis along $Z$).
- $X$-axis: Reference radial line passing through the root blade reference point at $\theta = 0$.
- $Y$-axis: Completes the right-handed Cartesian frame ($Y = Z \times X$).

### 1.2 Cylindrical Frame $(r, \theta, z)$
$$\begin{cases}
X = r \cos \theta \\
Y = r \sin \theta \\
Z = z
\end{cases}$$
- $r$: Radial station from shaft axis ($r = \xi \cdot R$, where $\xi = r/R \in [r_{\text{hub}}/R, 1.0]$).
- $\theta$: Angular polar position around shaft axis.
- $z$: Axial coordinate along shaft axis.

---

## 2. Propeller Helical Geometry & Pitch Calculations

### 2.1 Pitch Line and Pitch Angle
For a helical surface with pitch $P(r)$ (often designated $H(r)$ in Vietnamese naval architecture literature):
$$\phi(r) = \arctan\left(\frac{P(r)}{2\pi r}\right)$$
- When pitch is constant across the blade ($P(r) = P_0 = \text{const}$), pitch angle $\phi(r)$ decreases hyperbolically from hub to tip:
  $$\phi(r_{\text{hub}}) > \phi(0.5R) > \phi(R)$$
- At any cylindrical cylinder of radius $r$, unwrapping the cylinder into a 2D plane yields a right-angled triangle (the **pitch triangle** or **tam giác bước xoắn**):
  - Base: $2\pi r$
  - Height: $P(r)$
  - Hypotenuse: Helix path along the blade face pitch line at angle $\phi(r)$.

---

## 3. Skew and Rake Transformations

### 3.1 Skew ($\theta_s$ or $c_s$)
Skew shifts the blade sections tangentially in the rotational plane:
$$\theta = \theta_{\text{helix}} + \theta_{\text{skew}}(r)$$
- Skew angle $\theta_s(r)$ shifts coordinates by:
  $$\begin{cases}
  X_{\text{skew}} = r \cos(\theta + \theta_s(r)) \\
  Y_{\text{skew}} = r \sin(\theta + \theta_s(r))
  \end{cases}$$

### 3.2 Rake ($z_R$ or $i_G$)
Rake shifts the blade sections axially along the shaft direction:
$$z = z_{\text{helix}} + z_{\text{rake}}(r)$$
- Constant rake angle $i_G$: $z_{\text{rake}}(r) = (r - r_{\text{hub}}) \tan(i_G)$.
- In technical drawings, rake creates an inclination of the blade generator line in the side projection view.

---

## 4. Blade Section Transformation & Projection

Each blade section at radius $r_i$ is defined as a 2D airfoil/hydrofoil profile:
- Chord length: $c(r_i)$
- Maximum thickness: $t_{\text{max}}(r_i)$
- Face ordinate: $y_{\text{face}}(s)$, Back ordinate: $y_{\text{back}}(s)$, where $s \in [0, c(r_i)]$ is the distance along the chord line from leading edge to trailing edge.

### 4.1 Cylindrical Conformal Mapping to Flat Sheet
In engineering drawings, blade sections are represented in two standard ways:
1. **Developed / Expanded Profile View (Mặt trải / Mặt khai triển)**:
   - Sections are laid flat on the drawing sheet along a common pitch line or maximum thickness ordinate line.
   - Preserves true chord length $c(r_i)$ and true section thickness distribution $t(s)$.
2. **Projected View (Hình chiếu cánh)**:
   - Orthographic projection of the 3D helical blade onto the transverse plane ($XY$ plane perpendicular to shaft axis).
   - Apparent chord is compressed by factor $\cos\phi(r)$ and curved into an elliptical arc:
     $$c_{\text{proj}}(r) \approx c(r) \cdot \cos(\phi(r))$$

---

## 5. Hub Geometry & Taper Transformation

The hub bore connects to the propeller shaft via a standardized conical taper:
- Standard marine taper ratio: $T = 1:10$ (meaning diameter decreases by $1\text{ mm}$ over $10\text{ mm}$ length) or $1:12$.
- Semi-taper angle: $\alpha_{\text{taper}} = \arctan(0.5 \cdot T) = \arctan(0.05) \approx 2.8624^\circ$.
- Bore diameter at position $z$:
  $$D_{\text{bore}}(z) = D_{\text{large}} - T \cdot z$$
- Keyway: Rectangular or parallel keyed slot oriented along the cone surface or shaft axis with standard width $b_{\text{key}}$ and depth $t_{\text{key}}$.
