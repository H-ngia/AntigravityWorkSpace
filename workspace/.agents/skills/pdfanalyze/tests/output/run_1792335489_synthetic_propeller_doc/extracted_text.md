# TỔNG HỢP NỘI DUNG TÀI LIỆU KỸ THUẬT: SYNTHETIC_PROPELLER_DOC.PDF
> **Nguồn trích xuất gốc:** `synthetic_propeller_doc.pdf` | **Mã băm SHA-256:** `2bb5c5ed9ee25ec4...`
> **Quy mô:** 5 trang | **Trạng thái kiểm định:** **`[PASS]`**
> **Tiêu chuẩn học thuật:** Toàn bộ công thức, bảng biểu và nhận định đều được gắn nhãn định vị trang nguồn `[Page X]` tuyệt đối bảo toàn sự thật.

---

## 1. MỤC LỤC TÀI LIỆU VÀ CẤU TRÚC PHÂN CẤP

  - **H·C VI·N K· THU·T QUÂN S·** `[Trang 1]`
  - **1.2. Phân Tích Tr··ng Dòng ·a C·t** `[Trang 2]`
  - **1.4. B·ng Phân B· Hình H·c Cánh Chân V·t B-Series** `[Trang 4]`

---

## 2. HỆ THỐNG CÔNG THỨC & DANH MỤC PHƯƠNG TRÌNH TOÁN HỌC

| Mã PT | Trang nguồn | Công thức toán học (LaTeX) | Ký hiệu nhận diện | Trạng thái kiểm định | Ảnh đối chiếu |
|---|---|---|---|---|---|
| `eq_p3_001` | `Trang 3` | $K_T = T / (rho * n^2 * D^4)$ | `=`, `/`, `*`, `^`, `*`, `^` | **PASS** | [Xem ảnh](equations/eq_p3_001.png) |
| `eq_p3_002` | `Trang 3` | $K_Q = Q / (rho * n^2 * D^5)$ | `=`, `/`, `*`, `^`, `*`, `^` | **PASS** | [Xem ảnh](equations/eq_p3_002.png) |
| `eq_p3_003` | `Trang 3` | $div(V) = partial(rho) / partial(t) + nabla * (rho * V) = 0$ | `=`, `/`, `+`, `*`, `*`, `=` | **PASS** | [Xem ảnh](equations/eq_p3_003.png) |
| `eq_p3_004` | `Trang 3` | $Góc tr··t alpha = theta - arctan(V_A / (2 * pi * n * r))$ | `=`, `-`, `/`, `*`, `*`, `*` | **PASS** | [Xem ảnh](equations/eq_p3_004.png) |

---

## 3. DANH MỤC BẢNG BIỂU & DỮ LIỆU THỰC NGHIỆM ĐÃ KIỂM ĐỊNH

### Bảng `tbl_p2_001`: Trích xuất tại Trang 2 (14 hàng x 8 cột)
> **Nguồn kiểm chứng:** `tables/tbl_p2_001.csv` | **Cắt trực tiếp từ trang PDF:** `tables/tbl_p2_001_crop.png`

| 1.2. | Phân | Tích | Tr··ng | Dòng ·a C·t |  |  |  |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |
| C·t 1: | Lý Thu | y·t V·n | T·c C·m | ·ng | C·t 2: L·c | Nâng | Và |
|  |  |  |  |  |  |  |  |
| Khi ch | ân v·t q | uay tr | ong n··c, | các cánh | L·c nâng | sinh r | a c |
|  |  |  |  |  |  |  |  |
| t·o ra | s· thay · | ·i ··ng | l··ng. |  | áp su·t gi· | a m·t | ··y |
|  |  |  |  |  |  |  |  |
| Dòng | xoáy ··· | c hình | thành t·i | mép sau | H· s· l·c n | âng C | L p |
|  |  |  |  |  |  |  |  |
| và ph | át tri·n v | · phía | h· l·u. |  | và hình d· | ng pr | ofin |
|  |  |  |  |  |  |  |  |
| Áp su | ·t m·t hú | t gi·m | xu·ng r·t | th·p, | Hi·u su·t c | hân v | ·t ·· |
|  |  |  |  |  |  |  |  |
| có th· | d·n ··n | hi·n t·· | ng b·t khí | . | t·n hao c· | m ·ng | và |


### Bảng `tbl_p3_001`: Trích xuất tại Trang 3 (14 hàng x 4 cột)
> **Nguồn kiểm chứng:** `tables/tbl_p3_001.csv` | **Cắt trực tiếp từ trang PDF:** `tables/tbl_p3_001_crop.png`

| 1.3. H· | Th·ng | Ph··n | g Trì |
| --- | --- | --- | --- |
|  |  |  |  |
| H· s· l·c · | ·y không | th· n | guyê |
|  |  |  |  |
| K_T | = T / ( | rho * | n^2 |
|  |  |  |  |
| H· s· mô | men qu | ay kh | ông th |
|  |  |  |  |
| K_Q | = Q / | (rho | * n^2 |
|  |  |  |  |
| Ph··ng trì | nh liên t | ·c v·i | ký hi· |
|  |  |  |  |
| div(V | ) = par | tial(r | ho) / |
|  |  |  |  |
| Góc | tr··t alp | ha = | theta |


### Bảng `tbl_p4_001`: Trích xuất tại Trang 4 (4 hàng x 5 cột)
> **Nguồn kiểm chứng:** `tables/tbl_p4_001.csv` | **Cắt trực tiếp từ trang PDF:** `tables/tbl_p4_001_crop.png`

| Bán kính r/R | Dây cánh c/D | B··c P/D | Góc nghiêng | Chi·u dày t/c |
| --- | --- | --- | --- | --- |
| 0.20 | 0.156 | 1.000 | 0.00 | 0.205 |
| 0.40 | 0.210 | 1.000 | 2.15 | 0.142 |
| 0.60 | 0.245 | 1.000 | 5.30 | 0.088 |
| 0.80 | 0.220 | 1.000 | 8.70 | 0.045 |



---

## 4. DANH MỤC HÌNH ẢNH & SƠ ĐỒ ĐỒ HỌA KỸ THUẬT NGUYÊN BẢN

| Mã hình | Trang | Kích thước (px) | Định dạng | Phân loại | Đường dẫn tệp |
|---|---|---|---|---|---|
| `img_p5_001` | `Trang 5` | 1240 x 1755 | `PNG` | Ảnh bitmap nhúng | `[images/img_p5_001.png](images/img_p5_001.png)` |



---

## 5. TOÀN VĂN NỘI DUNG VĂN BẢN TRÍCH XUẤT (THEO THỨ TỰ ĐỌC NGUYÊN BẢN)


### --- TRANG 1 ---


## H·C VI·N K· THU·T QUÂN S·


Ch··ng 1: C· S· Th·y Khí ··ng L·c H·c Chân V·t Tàu Th·y


Tài li·u này trình bày các nguyên lý c· b·n c·a lý thuy·t dòng ch·y bao quanh cánh chân v·t. M·c tiêu là xác ··nh tr··


1.1. Các Gi· Thi·t Th·y ··ng C· B·n


Dòng ch·t l·ng ···c xem là không nén ···c, ··ng nh·t và ··ng nhi·t. S· Reynolds ·· l·n ·· b· qua ·nh h··ng c·a ma sát ph


### --- TRANG 2 ---


## 1.2. Phân Tích Tr··ng Dòng ·a C·t


C·t 1: Lý Thuy·t V·n T·c C·m ·ng


Khi chân v·t quay trong n··c, các cánh


t·o ra s· thay ··i ··ng l··ng.


Dòng xoáy ···c hình thành t·i mép sau


và phát tri·n v· phía h· l·u.


Áp su·t m·t hút gi·m xu·ng r·t th·p,


có th· d·n ··n hi·n t··ng b·t khí.


C·t 2: L·c Nâng Và L·c C·n Cánh


L·c nâng sinh ra ch· y·u do chênh l·ch


áp su·t gi·a m·t ··y và m·t hút.


H· s· l·c nâng CL ph· thu·c vào góc t·i


và hình d·ng profin cánh.


Hi·u su·t chân v·t ··t c·c ··i khi


t·n hao c·m ·ng và ma sát nh· nh·t.


### --- TRANG 3 ---


1.3. H· Th·ng Ph··ng Trình Th·y ··ng


H· s· l·c ··y không th· nguyên:


K_T = T / (rho * n^2 * D^4)


H· s· mô men quay không th· nguyên:


K_Q = Q / (rho * n^2 * D^5)


Ph··ng trình liên t·c v·i ký hi·u Hy L·p:


div(V) = partial(rho) / partial(t) + nabla * (rho * V) = 0


Góc tr··t alpha = theta - arctan(V_A / (2 * pi * n * r))


Hình 1.1: S· ·· profin cánh th·y ··ng h·c và góc t·i


### --- TRANG 4 ---


## 1.4. B·ng Phân B· Hình H·c Cánh Chân V·t B-Series


Bán kính r/R
Dây cánh c/D
B··c P/D
Góc nghiêng
Chi·u dày t/c


0.20
0.156
1.000
0.00
0.205


0.40
0.210
1.000
2.15
0.142


0.60
0.245
1.000
5.30
0.088


0.80
0.220
1.000
8.70
0.045


### --- TRANG 5 ---


TAI LI-U SCAN L-CH S. - TH. NGHI-M MO HiNH


K-t qu- -o I-c kéo t-i b- th- Wageningen Marin 1984.


H. s- Ic -y -0 -.-c KT = 0.245, KQ = 0.0385 t-i J = 0.6.


Hi-n t--ng xam thc b-t u xu-t hi-n t-i mep hut khi sigma = 1.25
