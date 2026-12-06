# Drawing Sheet Layout, Title Block, and Tables Architecture

## 1. Standard Propeller Drawing Sheet Layout (Landscape)

A professional marine propeller engineering drawing (such as Reference `cv01-Model (1).pdf`) organizes information into five primary functional zones:

```
┌────────────────────────────────────────────────────────────────────────────────────────────┐
│ [ZONE 1: DRAWING BORDER & MARGINS] (20mm Left, 10mm Top/Right/Bottom)                     │
│ ┌───────────────────────────────────────┬────────────────────────────────────────────────┐ │
│ │                                       │ [ZONE 4: DATA TABLES]                          │ │
│ │ [ZONE 2: PRIMARY PROJECTIONS]         │ 1. BẢNG TRỊ SỐ TIẾT DIỆN CÁNH                  │ │
│ │                                       │    (Blade Section Coordinates Table)           │ │
│ │ • Hình chiếu chính / mặt trải         │    - r/R = 0.2 to 0.9 stations                 │ │
│ │   (Transverse / Expanded Blade View)  │    - Chord, thickness, offsets                 │ │
│ │ • Hình chiếu cạnh / mặt cắt củ        ├────────────────────────────────────────────────┤ │
│ │   (Axial Section / Hub & Rake View)   │ 2. TAM GIÁC ĐÚC (Casting Pitch Triangle)       │ │
│ │                                       │    - Baseline 2*pi*Rm, pitch H, angle phi      │ │
│ │                                       ├────────────────────────────────────────────────┤ │
│ │                                       │ 3. THÔNG SỐ CHỦ YẾU (Principal Parameters)     │ │
│ │                                       │    - Ltk, Bk, d, Engine, Ne, D, H/D, Z, theta  │ │
│ ├───────────────────────────────────────┴────────────────────────────────────────────────┤ │
│ │ [ZONE 3: TECHNICAL NOTES / YÊU CẦU KỸ THUẬT]           │ [ZONE 5: TITLE BLOCK]         │ │
│ │ 1. Gia công lõi củ chân vịt theo trục chân vịt...       │ Tên: CHÂN VỊT                 │ │
│ │ 2. Cân bằng tĩnh theo ISO 484 Class II...              │ TL: 1/2.5                     │ │
│ │ 3. Bề mặt cánh đạt độ nhẵn Ra 1.6 / V7...              │ Thiết kế / Vẽ / K.tra / Duyệt │ │
│ └────────────────────────────────────────────────────────┴───────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Title Block Standards (Khung Tên Bản Vẽ)

### 2.1 Standard Dimensions (TCVN / Shipbuilding Convention)
- Width: $180\text{ mm}$ (or $140\text{ mm}$ compact)
- Height: $45\text{ mm}$ (or $32\text{ mm}$ compact / $65\text{ mm}$ ISO)
- Origin: Attached to bottom-right inner border corner $(X_{\text{border\_max}}, Y_{\text{border\_min}})$.

### 2.2 Title Block Field Structure
```
┌───────────────────────────────────────────────┬──────┬─────────┬───────────────┐
│ CÔNG TRÌNH / TÀU:                             │ KÝ HIỆU BẢN VẼ:                │
│ TÀU VẬN TẢI THỦY NỘI ĐỊA 730 CV              │ PROPCON-CV-01                 │
├─────────────┬──────────────┬──────────────────┼──────┴─────────┴───────────────┤
│ THIẾT KẾ    │ Kỹ sư A      │ Ngày: 2026-11-04 │ TÊN CHI TIẾT:                  │
├─────────────┼──────────────┼──────────────────┤ CHÂN VỊT (PROPELLER)           │
│ KIỂM TRA    │ Kỹ sư B      │ Ngày: 2026-11-04 │                                │
├─────────────┼──────────────┼──────────────────┼─────────┬──────────────┬───────┤
│ DUYỆT       │ Trưởng phòng │ Ngày: 2026-11-04 │ TỈ LỆ:  │ TRỌNG LƯỢNG: │ TỜ:   │
├─────────────┴──────────────┴──────────────────┤ 1:2.5   │ 204 kg       │ 1 / 1 │
│ ĐƠN VỊ THIẾT KẾ: PROPCON CAD AUTOMATION       └─────────┴──────────────┴───────┘
```

---

## 3. "THÔNG SỐ CHỦ YẾU" (Principal Parameters Table)

This table summarizes vessel particulars and propeller characteristics. Derived directly from reference `cv01-Model (1).pdf`:

| STT | Tên thông số (Parameter) | Ký hiệu (Symbol) | Trị số (Value) | Đơn vị (Unit) |
|---|---|---|---|---|
| 1 | Chiều dài thiết kế | $L_{tk}$ | 44.0 | m |
| 2 | Chiều rộng thiết kế | $B_k$ | 10.0 | m |
| 3 | Chiều cao mạn boong | $D$ | 3.35 | m |
| 4 | Chiều chìm thiết kế | $d$ | 3.00 | m |
| 5 | Kiểu máy chính | Engine | YANMAR-LX | - |
| 6 | Công suất máy chính | $N_e$ | 730 | CV |
| 7 | Vận tốc tàu | $v$ | 14.5 | km/h |
| 8 | Đường kính chân vịt | $D$ | 1.35 | m |
| 9 | Tỷ số bước xoắn | $H/D$ | 0.55 | - |
| 10 | Bước hình học | $H$ | 0.7425 | m |
| 11 | Số cánh | $Z$ | 4 | cánh |
| 12 | Tỷ số mặt đĩa | $\theta$ ($A_E/A_0$) | 0.45 | - |
| 13 | Chiều quay | Rotation | Quay phải (RH) | - |
| 14 | Vòng quay máy | $n_m$ | 2200 | vg/ph |
| 15 | Vòng quay chân vịt | $n_{cv}$ | 616.2 | vg/ph |
| 16 | Tỷ số truyền hộp số | $i$ | 3.57 | - |
| 17 | Trọng lượng chân vịt | Mass | 204 | kg |
| 18 | Vật liệu chân vịt | Material | Cu3 / Đồng hợp kim | - |

---

## 4. "BẢNG TRỊ SỐ TIẾT DIỆN CÁNH" (Blade Section Offsets Table)

Extracted from reference `cv01-Model (1).pdf`, this table governs blade manufacture:

| $r/R$ | $r$ (mm) | $e_{\text{max}}$ (mm) | Chords $b$ (mm) | Distance to TE (20%–100%) | Distance to LE (20%–100%) | Face/Back Offsets |
|---|---|---|---|---|---|---|
| **0.2** | 135.0 | 65.0 | 253.0 | Offsets along chord | Offsets along chord | Precise hydrofoil offsets |
| **0.3** | 202.5 | 58.0 | 310.0 | ... | ... | ... |
| **0.4** | 270.0 | 50.0 | 328.0 | ... | ... | ... |
| **0.5** | 337.5 | 43.0 | 338.0 | ... | ... | ... |
| **0.6** | 405.0 | 35.0 | 337.0 | ... | ... | ... |
| **0.7** | 472.5 | 28.0 | 314.0 | ... | ... | ... |
| **0.8** | 540.0 | 20.0 | 256.0 | ... | ... | ... |
| **0.9** | 607.5 | 13.0 | 156.0 | ... | ... | ... |

---

## 5. "TAM GIÁC ĐÚC" (Casting Pitch Triangle) Box

- Placed in dedicated region with scale indicator (typically `TL 1/25`).
- Label: `Xây dựng tại bán kính Rm = 735 mm`.
- Base horizontal line: Represents circumferential unrolled distance at $R_m$.
- Vertical line: Represents axial pitch $H$.
- Hypotenuse: Guide sweep angle for foundry blade sand pattern.
