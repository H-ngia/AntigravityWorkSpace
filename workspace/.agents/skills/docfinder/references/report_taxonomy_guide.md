# PROPCON 2.5 Report & Asset Taxonomy Guide

Tài liệu hướng dẫn phân loại, cấu trúc thư mục và quy chuẩn tìm kiếm hệ thống báo cáo kỹ thuật và dữ liệu trực quan trong dự án PROPCON 2.5 (Tuân thủ Điều 7 và Điều 11 của `AGENTS.md`).

---

## 1. NGUYÊN TẮC BẢO TOÀN DỮ LIỆU BÁO CÁO (STRICT PRESERVATION)

Theo Điều 1 và Điều 3 của `AGENTS.md`:
- **Chỉ đọc và đối soát:** Khi tìm kiếm và rà soát tài liệu, Agent tuyệt đối không chỉnh sửa nội dung, không viết lại, không định dạng lại, không đổi tên hoặc di chuyển tệp gốc.
- **Không ghi đè ngẫu nhiên:** Không bao giờ xuất tệp tạm vào các thư mục báo cáo chính thức.
- **Phân loại rõ ràng:** Mọi báo cáo mới khi được người dùng yêu cầu tạo ra bắt buộc phải lưu vào đúng nhóm chức năng tiếng Anh chuẩn bên trong `Document/`.

---

## 2. HỆ THỐNG THƯ MỤC BÁO CÁO CHUẨN TRONG `Document/`

| Thư mục chuẩn | Chức năng & Nội dung chứa | Ví dụ tệp điển hình |
| :--- | :--- | :--- |
| `Document/AlgorithmResearch/` | Báo cáo nghiên cứu thuật toán, công thức toán học, mô hình lý thuyết (BEMT, LLT, lọc Runge, Spline, Fillet, OpenProp). | `Bao_Cao_Nghien_Cuu_Chuyen_Sau_Thuat_Toan_Hybrid_BEMT_LLT_Mode7.pdf`, `Spatial_Elliptic_Tangent_Runge_Filter_Algorithm_Analysis.pdf` |
| `Document/ArchitectureDesign/` | Tài liệu thiết kế kiến trúc hệ thống, phân tích xung đột module, sơ đồ luồng dữ liệu, lộ trình tích hợp phần mềm. | `System_Conflict_and_Assembly_Integration_Audit_Report.md`, `PROPCON_MASTER_ARCHITECTURE_FLOWCHART.svg` |
| `Document/MechanicalReports/` | Báo cáo kỹ thuật cơ khí, thủy động lực học, benchmark thực nghiệm bể thử, quy chuẩn FPP/CPP. | `marine_propeller_benchmark_report.md`, `Bao_Cao_Kiem_Thu_Mode7_Hybrid_5_Truong_Hop_Va_Danh_Gia_BEMT_LLT.pdf` |
| `Document/ErrorAnalysis/` | Báo cáo điều tra nguyên nhân gốc rễ (RCA), debug lỗi hình học CAD, dập tắt crash .NET CLR, sửa lỗi xoắn gốc cánh. | `Bao_Cao_Dieu_Tra_Nguyen_Nhan_Goc_Fillet_Viewer_Va_SpaceClaim.pdf`, `Bao_Cao_Phan_Tich_Chuyen_Sau_Va_Ke_Hoach_Khac_Phuc_OpenVSP_Va_Hover_BEMT.md` |
| `Document/ProgressReports/` | Báo cáo tiến độ đồ án chuyên ngành, các mốc nghiệm thu giai đoạn tích hợp SpaceClaim/Fluent Meshing. | `Bao_Cao_Tien_Do_Do_An_Chuyen_Nganh_PROPCON.pdf`, `Bao_Cao_Tien_Do_Chuong_5_Tu_Dong_Hoa_CFD_Domain_SpaceClaim.pdf` |
| `Document/IllustrativeData/` | Hình ảnh minh họa phục vụ nghiên cứu, kết quả đối chứng 3D, biểu đồ hiệu năng, sơ đồ kiến trúc xuất bản. | `50000_Doi_Chieu_Hinh_Mau.png`, `Conformal_Fillet_Master_4_Cases_Comparison.png` |

---

## 3. PHÂN ĐỊNH GIỮA DỮ LIỆU BÁO CÁO VÀ KẾT QUẢ CHẠY CHƯƠNG TRÌNH

Cần phân biệt rõ hai nhóm tài nguyên:
- **Ảnh phục vụ báo cáo / nghiên cứu:** Lưu tại `Document/IllustrativeData/`.
- **Ảnh đầu ra do người dùng vận hành phần mềm tạo ra (3D viewer screenshots, CFD mesh plots):** Lưu tại `PROPCON/Result/IMAGE/` (quản lý bởi hàm `config.paths.get_image_output_dir()`).

---

## 4. QUY CHUẨN ĐƯỜNG DẪN TỆP (FILE LINKS)

- Mọi tệp tài liệu khi báo cáo cho người dùng bắt buộc tạo đường dẫn nhấp được theo chuẩn Markdown với cú pháp:
  `[Tên_Tệp.định_dạng](file:///Đường_dẫn_tuyệt_đối_dùng_gạch_chéo_xuôi)`
- Ví dụ:
  `[Báo cáo Chương 5](file:///G:/My%20Drive/PROPCON2.5/Document/ProgressReports/pdf/Bao_Cao_Tien_Do_Chuong_5_Tu_Dong_Hoa_CFD_Domain_SpaceClaim.pdf)`
