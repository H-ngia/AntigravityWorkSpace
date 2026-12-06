# Marine Propeller Technical Drawing Standards & Anatomy

## 1. Complete Propeller Drawing Anatomy

Drawing a marine propeller requires combining four interdependent graphical representations onto a single engineering sheet:

```
┌───────────────────────────────────────────────────────────────────────────────────┐
│                           PROPELLER DRAWING COMPONENTS                             │
├──────────────────────────────┬──────────────────────────────┬─────────────────────┤
│ 1. TRANSVERSE VIEW           │ 2. AXIAL SECTION VIEW        │ 3. BLADE SECTIONS   │
│ - Projected blade outline    │ - Hub longitudinal section   │ - Profiles at:      │
│ - Expanded blade outline     │ - Shaft taper bore 1:10      │   r/R = 0.2 to 0.9  │
│ - Rotation arrow (RH / LH)   │ - Keyway and depth           │ - Chord & thickness │
│ - Reference radius arcs      │ - Blade rake angle & offset  │ - Pitch angle phi   │
│ - Pitch reference lines      │ - Root fillet (R0 = 0.04 D)  │ - Face / back lines │
├──────────────────────────────┴──────────────────────────────┴─────────────────────┤
│ 4. MANUFACTURING & DESIGN DATA TABLES                                             │
│ - THÔNG SỐ CHỦ YẾU (Vessel particulars & propeller design parameters)              │
│ - BẢNG TRỊ SỐ TIẾT DIỆN CÁNH (Airfoil coordinates: LE/TE offsets & thickness)     │
│ - TAM GIÁC ĐÚC (Casting pitch triangle for foundry mold sweeps)                   │
│ - YÊU CẦU KỸ THUẬT (Manufacturing, balancing, tolerance, surface finish notes)    │
│ - KHUNG TÊN (Standard shipyard title block)                                       │
└───────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Drawing Sequence (Theo giáo trình Đóng tàu & HH CHAN VIT)

According to Reference `HH CHAN VIT (1).pdf` Section 2 (*Vẽ chân vịt*):

### Bước 1: Vẽ các Profil mặt trải (Expanded Profiles)
1. Draw horizontal reference baseline for each radial station $r_i/R \in \{0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95\}$.
2. Locate the maximum thickness point $e_{\text{max}}$.
3. Plot trailing edge points (offset $20\%, 40\%, 60\%, 80\%, 100\%$) and leading edge points ($20\%, 40\%, 60\%, 80\%, 95\%, 100\%$) using the coordinates from the Blade Section Table.
4. Smoothly interpolate face and back curves using spline or tangent arcs.

### Bước 2: Vẽ hình chiếu cạnh / mặt cắt trục (Axial Section View)
1. Draw propeller shaft centerline ($Z$-axis).
2. Draw hub outer contours: length $L_{\text{hub}}$, fore diameter $D_{\text{fore}}$, aft diameter $D_{\text{aft}}$.
3. Draw internal shaft bore taper $1:10$ with counterbore recess $l_0 = (0.25 \text{ to } 0.3) L_{\text{hub}}$ and depth $t = 1\text{ to }2\text{ mm}$.
4. Draw keyway slot and bore chamfers ($1\times 45^\circ$).
5. Draw blade generator line with rake angle $i_G$ (or axial rake offset $z_R$).
6. Plot maximum thickness line $e_{\text{max}}(r)$ and blade envelope from root to tip.
7. Apply section hatching (`ANSI31`, thin line, layer `HATCH`) on cut metal regions.
8. Blend blade root into hub with fillet radius $R_0 = (0.03 \text{ to } 0.04) D$.

### Bước 3: Vẽ hình chiếu chính theo phương pháp khai triển Elip (Transverse View)
1. Draw shaft center $(0,0)$ and concentric reference circles at radii $r_i = \xi_i R$.
2. For each radius $r_i$, compute projected chord:
   $$c_{\text{proj}}(r_i) = c(r_i) \cdot \cos(\phi(r_i))$$
3. Project leading edge and trailing edge points onto corresponding radial arc.
4. Draw smooth outer blade contour through LE points, tip, and TE points.
5. If multi-bladed ($Z = 3, 4, 5$), rotate blade contour by $\Delta\theta = \frac{360^\circ}{Z}$ around shaft center.
6. Add rotation direction arrow ("Chiều quay phải" / Clockwise from aft looking forward).

### Bước 4: Vẽ Tam giác đúc (Casting Pitch Triangle)
According to Reference `tinh tam giac duc.pdf`:
1. Choose reference mold radius $R_m$ (typically $R_m = 735\text{ mm}$ for $D = 1350\text{ mm}$, i.e. $R_m \approx 1.09 R$).
2. Draw horizontal base length $L = \frac{2\pi R_m \theta}{360^\circ}$.
3. Draw vertical rise $h = \frac{H \theta}{360^\circ}$.
4. Connect hypotenuse and annotate pitch angle and casting allowance notes.

---

## 3. Standard Technical Notes (Yêu cầu kỹ thuật)

Authentic propeller drawing notes extracted from `cv01-Model (1).pdf` and `chanvit (1).pdf`:

1. **Gia công cơ khí**:
   - Gia công lỗ côn củ chân vịt theo độ côn $1:10$ phù hợp với trục chân vịt thực tế (thử bột màu đạt tiếp xúc $\ge 75\%$).
   - Rãnh then gia công theo TCVN / ISO với độ nhẵn bề mặt $\nabla 7$ ($Ra \le 1.6\ \mu\text{m}$).
2. **Độ nhẵn bề mặt cánh**:
   - Bề mặt làm việc của cánh (mặt hút và mặt đẩy) phải mài nhẵn, đánh bóng đạt độ nhẵn $\nabla 6 - \nabla 7$ ($Ra \le 1.6\ \mu\text{m}$).
   - Mép dẫn và mép thoát cánh vê tròn đều theo bán kính thiết kế, không có ba via, vết nứt hay bọt khí.
3. **Cân bằng động / Cân bằng tĩnh**:
   - Chân vịt sau khi gia công xong phải được cân bằng tĩnh trên hai gối đỡ dao (hoặc con lăn) theo tiêu chuẩn ISO 484/2 Cấp II (hoặc Cấp I).
   - Lượng mất cân bằng dư không vượt quá giới hạn cho phép theo quy phạm.
4. **Vật liệu chế tạo**:
   - Đúc bằng hợp kim đồng Cu3 (đồng-nhôm-niken-sắt БрАЖН 9-4-4) hoặc đồng thau mangan Cu1.
