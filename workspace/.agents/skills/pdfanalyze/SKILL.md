---
name: pdfanalyze
description: >-
  Phân tích, bóc tách và tổng hợp tài liệu PDF chuyên nghiệp (giáo trình đại học, đề cương ôn thi,
  bài báo khoa học toán lý kỹ thuật, báo cáo cơ học CFD, PDF scan, bảng biểu, sơ đồ vector).
  Tích hợp Docling, PyMuPDF, PDFPlumber, RapidOCR offline và Quality Gate độc lập.
  Kích hoạt khi người dùng nhập /pdfanalyze, "phân tích PDF", "trích xuất PDF", "tóm tắt giáo trình",
  "lập đề cương ôn thi", "bóc tách công thức toán", "đọc PDF scan", "pdf audit".
---

# Hệ Thống Xử Lý Tài Liệu & Trí Tuệ Tài Liệu Kỹ Thuật (`/pdfanalyze`)

Skill `/pdfanalyze` là hệ thống Document Intelligence chuẩn công nghiệp được xây dựng chuyên biệt cho môi trường **Antigravity & Gravity**. Skill này giải quyết triệt để các thách thức lớn nhất khi xử lý tài liệu kỹ thuật, hàng không, cơ học chất lưu (CFD), giáo trình đại học và tài liệu ôn thi:

- Trích xuất chính xác công thức toán học kèm cắt ảnh gốc để kiểm chứng (không hallucination, không bịa công thức).
- Phục hồi đúng thứ tự đọc văn bản nhiều cột (2-3 columns reading flow).
- Bóc tách nguyên vẹn bảng số liệu phức tạp xuất ra định dạng Markdown và CSV.
- Tự động nhận diện sơ đồ kỹ thuật vẽ bằng đường nét vector và cắt ảnh trực tiếp từ trang.
- Nhận diện ký tự quang học nơ-ron (RapidOCR / ONNX) cho tài liệu scan hoặc font chữ bị lỗi mã hóa (mojibake).
- Hệ thống kiểm định chất lượng độc lập (**Quality Gate**) gắn nhãn `PASS`, `WARNING`, `FAIL` kèm cơ chế tự phục hồi (**Self-Healing**).
- Tổng hợp tài liệu Gravity với tiêu chuẩn trích dẫn nguồn `[Page X]` và bảng biểu chuẩn sắc đỏ thẫm `#800000` theo **Mục 11 `AGENTS.md`**.

---

## 1. Kiến Trúc Hệ Thống

```mermaid
flowchart TD
    InputPDF["Tài liệu PDF gốc (Bảo toàn SHA-256)"] --> TraceInit["Traceability Store (Khởi tạo kho vết)"]
    TraceInit --> Router["Document Router (Phân loại cấp trang & tài liệu)"]
    
    Router --> EngineSelect{"Lựa chọn Engine điều phối"}
    EngineSelect -->|"Standard (Mặc định)"| PyMuPDF["PyMuPDF Engine (Layout, Sơ đồ, Cắt ảnh)"]
    EngineSelect -->|"High Accuracy"| Docling["IBM Docling Engine (Cấu trúc phân cấp sâu)"]
    EngineSelect -->|"Scanned / OCR"| RapidOCR["RapidOCR Neural Engine (Offline ONNX)"]
    
    PyMuPDF --> TableEnhance["PDFPlumber Table Engine (Lưới bảng biểu)"]
    TableEnhance --> QualityGate["Quality Gate Audit (Kiểm tra 5 tiêu chí)"]
    Docling --> QualityGate
    RapidOCR --> QualityGate
    
    QualityGate --> GateDecision{"Đạt chuẩn Quality Gate?"}
    GateDecision -->|"Cảnh báo / Thiếu sót"| SelfHealing["Self-Healing Loop (OCR / Bảng bổ sung)"]
    SelfHealing --> QualityGate
    GateDecision -->|"PASS / WARNING"| Synthesis["Gravity Synthesis Engine"]
    
    Synthesis --> Output1["extracted_text.md (Toàn văn & Mục lục)"]
    Synthesis --> Output2["study_guide.md (Đề cương ôn thi trọng điểm)"]
    Synthesis --> Output3["equation_catalog.md (Danh mục phương trình LaTeX)"]
    Synthesis --> Output4["data_tables.md (Bảng dữ liệu & CSV)"]
    Synthesis --> Manifest["manifest.json & quality_report.md"]
```

---

## 2. Môi Trường Thực Thi Cô Lập (Virtualenv)

Để bảo đảm tính ổn định tuyệt đối và tuân thủ nguyên tắc **"Preserve first, upgrade only"** của `AGENTS.md`, toàn bộ các thư viện học máy và OCR nặng được cô lập trong môi trường ảo chuyên dụng, không gây xung đột với thư viện CAD/khoa học của PROPCON:

- **Đường dẫn Python thực thi:**
  `C:\Users\PC\.gemini\antigravity\envs\pdfanalyze_env\Scripts\python.exe`
- **Mã nguồn gói xử lý:**
  `g:\My Drive\PROPCON2.5\.agents\skills\pdfanalyze\pdfanalyze\`

---

## 3. Các Chế Độ Hoạt Động (Execution Modes)

| Chế độ | Cờ lệnh | Mục đích sử dụng | Công nghệ chủ đạo |
|---|---|---|---|
| **Standard** *(Mặc định)* | `--mode standard` | Tài liệu kỹ thuật số chuẩn, bài báo khoa học, giáo trình có text layer | PyMuPDF + PDFPlumber + Selective OCR |
| **High Accuracy** | `--mode high_accuracy` | Tài liệu có cấu trúc ngữ nghĩa phức tạp, nhiều cấp đề mục | IBM Docling + PyMuPDF graphics |
| **OCR** | `--mode ocr` | Toàn bộ tài liệu là bản scan hoặc ảnh chụp sách, font chữ hỏng | RapidOCR (ONNX CRNN/DBNet) |
| **Audit** | `--mode audit` | Kiểm tra nhanh chất lượng file, phân loại cấu trúc mà không tạo file tổng hợp | Router + Quality Gate |

---

## 4. Hướng Dẫn Sử Dụng Chi Tiết

### 4.1. Lệnh thực thi từ Terminal

Khi người dùng yêu cầu phân tích một tài liệu PDF, chạy lệnh thông qua môi trường ảo đã đóng gói:

```powershell
# Chạy phân tích chuẩn (Standard mode)
& "C:\Users\PC\.gemini\antigravity\envs\pdfanalyze_env\Scripts\python.exe" -m pdfanalyze.cli "đường/dẫn/tai_lieu.pdf"

# Chạy chế độ High Accuracy (Docling)
& "C:\Users\PC\.gemini\antigravity\envs\pdfanalyze_env\Scripts\python.exe" -m pdfanalyze.cli "đường/dẫn/tai_lieu.pdf" --mode high_accuracy

# Chạy tài liệu scan (Neural OCR)
& "C:\Users\PC\.gemini\antigravity\envs\pdfanalyze_env\Scripts\python.exe" -m pdfanalyze.cli "đường/dẫn/tai_lieu_scan.pdf" --mode ocr

# Chỉ kiểm định chất lượng (Audit)
& "C:\Users\PC\.gemini\antigravity\envs\pdfanalyze_env\Scripts\python.exe" -m pdfanalyze.cli "đường/dẫn/tai_lieu.pdf" --mode audit

# Xử lý hàng loạt tài liệu trong một thư mục
& "C:\Users\PC\.gemini\antigravity\envs\pdfanalyze_env\Scripts\python.exe" -m pdfanalyze.cli "thư_mục_chứa_pdf" --batch
```

### 4.2. Tham số tùy chọn

- `--output-dir <path>`: Tùy biến thư mục lưu kết quả (mặc định: `./pdfanalyze_output/<run_id>`).
- `--dpi <int>`: Độ phân giải render kiểm chứng (mặc định: 150 DPI).
- `--retries <int>`: Số lượt tự phục hồi tự động khi phát hiện cảnh báo (mặc định: 1).
- `--no-study-guide`: Bỏ qua việc tạo tài liệu đề cương ôn thi.

---

## 5. Quy Chuẩn Đầu Ra & Cấu Trúc Thư Mục Kết Quả

Mỗi lượt phân tích tạo ra một thư mục run độc lập:
`pdfanalyze_output/run_<timestamp>_<pdf_name>/`

Bao gồm:
1. `source_integrity.json`: Ghi nhận SHA-256 gốc, kích thước, tổng trang, bảo đảm tính bất biến.
2. `document_classification.json`: Kết quả phân loại cấu trúc đa cột, toán học, bảng biểu, scan.
3. `quality_report.md`: Báo cáo chi tiết của Quality Gate đánh giá tính hoàn thiện, bảng biểu, ảnh và công thức.
4. `manifest.json`: Bản kê tổng thể thời gian thực thi, thống kê đối tượng và danh mục các tệp sinh ra.
5. `extracted_text.md`: Văn bản toàn văn đã chuẩn hóa theo thứ tự đọc, gắn thẻ `[Trang X]`.
6. `study_guide.md`: Đề cương ôn thi và câu hỏi trọng điểm dành cho sinh viên/kỹ sư.
7. `equation_catalog.md`: Bảng tra cứu toàn bộ công thức toán học LaTeX kèm ảnh cắt đối chiếu.
8. `data_tables.md`: Danh mục bảng biểu kèm đường dẫn đến từng file `.csv` độc lập trong thư mục `tables/`.
9. Thư mục phụ trợ:
   - `images/`: Ảnh bitmap nhúng và sơ đồ vector kỹ thuật được render sắc nét.
   - `tables/`: Tệp CSV và ảnh chụp từng bảng phục vụ QA.
   - `equations/`: Ảnh chụp độ phân giải cao từng vùng phương trình để đối chiếu ký hiệu.
   - `page_renders/`: Ảnh render toàn bộ từng trang (150 DPI) để rà soát trực quan.

---

## 6. Tiêu Chuẩn Trình Bày Bản Tổng Hợp (Gravity Synthesis)

- **Tuyệt đối trung thực với tài liệu nguồn:** Không bao giờ tự ý bịa đặt công thức hoặc suy đoán số liệu bị thiếu. Khi công thức không rõ ràng, ghi chú `UNVERIFIED` và kèm liên kết tới ảnh cắt gốc.
- **Định vị trang bắt buộc:** Mọi định lý, công thức, số liệu thực nghiệm phải có định danh `[Trang X]` hoặc `[Page X]`.
- **Tuân thủ quy chuẩn mỹ thuật PROPCON:** Bảng biểu định dạng Markdown theo phong cách đỏ thẫm `#800000`, tiêu đề rõ ràng, số liệu căn phải, chữ căn trái.
