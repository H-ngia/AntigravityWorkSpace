# HƯỚNG DẪN ÔN TẬP VÀ ĐỀ CƯƠNG HỌC THUẬT: SYNTHETIC_PROPELLER_DOC.PDF
> **Tài liệu nguồn:** `synthetic_propeller_doc.pdf` | **Mã băm:** `6d484f3781bb8fae...`
> **Tiêu chuẩn ôn thi:** Tóm tắt bản chất kỹ thuật, công thức trọng tâm và câu hỏi kiểm tra kèm định vị [Page X].

---

## 1. TỔNG QUAN VÀ KHÁI NIỆM TRỌNG TÂM

- **H·C VI·N K· THU·T QUÂN S·** `[Trang 1]`
- **1.2. Phân Tích Tr··ng Dòng ·a C·t** `[Trang 2]`
- **1.4. B·ng Phân B· Hình H·c Cánh Chân V·t B-Series** `[Trang 4]`

---

## 2. CÔNG THỨC TOÁN HỌC & ĐỊNH NGUYÊN BẮT BUỘC NHỚ

### Phương trình `eq_p3_001` `[Trang 3]`
$$K_T = T / (rho * n^2 * D^4)$$

> **Ký hiệu chính:** =, /, *, ^, *
> **Kiểm định:** `PASS`

### Phương trình `eq_p3_002` `[Trang 3]`
$$K_Q = Q / (rho * n^2 * D^5)$$

> **Ký hiệu chính:** =, /, *, ^, *
> **Kiểm định:** `PASS`

### Phương trình `eq_p3_003` `[Trang 3]`
$$div(V) = partial(rho) / partial(t) + nabla * (rho * V) = 0$$

> **Ký hiệu chính:** =, /, +, *, *
> **Kiểm định:** `PASS`

### Phương trình `eq_p3_004` `[Trang 3]`
$$Góc tr··t alpha = theta - arctan(V_A / (2 * pi * n * r))$$

> **Ký hiệu chính:** =, -, /, *, *
> **Kiểm định:** `PASS`


---

## 3. CÂU HỎI TỰ LUẬN VÀ BÀI TẬP ÔN THI TRỌNG ĐIỂM

1. **Giải thích các nguyên lý và hiện tượng vật lý cốt lõi** được trình bày trong tài liệu.
2. **Chứng minh và phân tích điều kiện biên** của các phương trình vi phân và công thức giải tích.
3. **Đối chiếu số liệu thực nghiệm trong các bảng dữ liệu** với kết quả tính toán lý thuyết.
4. **Đánh giá sai số và phạm vi áp dụng** của các mô hình toán học đã được thiết lập.