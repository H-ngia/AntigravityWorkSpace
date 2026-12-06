---
name: docfinder
description: >-
  Search, read, comprehend, and audit all past conversation transcripts and multi-format report files
  (.md, .docx, .pdf, .html). Use when the user asks to find, review, cross-reference, or summarize
  past conversations, historical decisions, research reports, technical documents, or verify facts
  across prior sessions and the Document/ repository.
---

# DocFinder: Chuyên Gia Tìm Kiếm, Đọc Hiểu Hội Thoại & Báo Cáo Kỹ Thuật

Skill **DocFinder** cung cấp quy trình và bộ công cụ chuyên dụng để AI:
1. **Đọc hiểu toàn bộ các cuộc trò chuyện (Conversation Transcripts):** Khai thác kho lưu trữ Antigravity (`<appDataDir>\brain\<conversation-id>`) để tìm lại mọi quyết định kỹ thuật, mã nguồn đã tạo, lỗi đã debug và chỉ đạo trước đó của người dùng.
2. **Đọc hiểu các tệp báo cáo đa định dạng (Multi-Format Reports):** Quét, trích xuất và phân tích chuyên sâu các tệp Markdown (`.md`), Word (`.docx`), PDF (`.pdf`), HTML (`.html`) trong toàn bộ kho lưu trữ `Document/` (và các thư mục dự án liên quan).
3. **Rà soát, đối chiếu và cung cấp kết quả chính xác 100%:** Tuyệt đối bảo toàn dữ liệu gốc (Strict Read-Only Preservation), không suy diễn (Zero Hallucination), cung cấp liên kết nhấp được (`file:///` và `conversation://`).

---

## 1. KHAI THÁC LỊCH SỬ HỘI THOẠI (CONVERSATION TRANSCRIPTS)

### 1.1. Cấu trúc lưu trữ Antigravity
Các cuộc trò chuyện được lưu trữ độc lập tại:
`<appDataDir>\brain\<conversation-id>\.system_generated\logs\`
(Mặc định trên Windows: `C:\Users\PC\.gemini\antigravity\brain\<conversation-id>\.system_generated\logs\`)

Mỗi phiên gồm 2 tệp JSON Lines (JSONL):
- `transcript.jsonl` (Compact): Tệp nhỏ gọn, chứa các bước tóm tắt.
- `transcript_full.jsonl` (Full): Chứa dữ liệu chi tiết đầy đủ khi một trường bị cắt ngắn (`truncated_fields`).

Cấu trúc mỗi dòng JSON:
```json
{
  "step_index": 0,
  "source": "USER_EXPLICIT",
  "type": "USER_INPUT",
  "created_at": "2026-10-27T14:40:00Z",
  "content": "Nội dung người dùng gửi...",
  "tool_calls": [],
  "truncated_fields": []
}
```

### 1.2. Công cụ quét tự động: `search_transcripts.py`
Sử dụng kịch bản được đóng gói kèm skill tại:
`scripts/search_transcripts.py`

#### A. Tìm kiếm từ khóa trên tất cả các cuộc trò chuyện:
```powershell
python ".agents/skills/docfinder/scripts/search_transcripts.py" --query "Hybrid BEMT-LLT" --max-results 5
```

#### B. Xem tóm tắt một cuộc trò chuyện cụ thể bằng Conversation ID:
```powershell
python ".agents/skills/docfinder/scripts/search_transcripts.py" --conv-id "3c24c29f-5c7d-4aef-985d-cbda021f09f9" --summary
```

#### C. Lấy nội dung chi tiết của một bước (Step) cụ thể:
```powershell
python ".agents/skills/docfinder/scripts/search_transcripts.py" --conv-id "3c24c29f-5c7d-4aef-985d-cbda021f09f9" --step 12 --full
```

#### D. Liệt kê các cuộc trò chuyện gần nhất:
```powershell
python ".agents/skills/docfinder/scripts/search_transcripts.py" --list-recent 10
```

### 1.3. Quy tắc tạo liên kết hội thoại
Luôn tạo liên kết theo chuẩn Antigravity scheme để người dùng mở trực tiếp cuộc trò chuyện trong giao diện:
`[Cuộc trò chuyện <conv-id>](conversation://<conversation-id>)`

---

## 2. ĐỌC HIỂU TÀI LIỆU BÁO CÁO (REPORT INGESTION & AUDITING)

### 2.1. Cấu trúc thư mục báo cáo chuẩn trong PROPCON 2.5
Toàn bộ tài liệu chính thức được lưu trữ tập trung tại `Document/`:
- `Document/AlgorithmResearch/`: Báo cáo nghiên cứu thuật toán (BEMT-LLT, lọc Runge, Spline, Fillet, OpenProp, PropGen...).
- `Document/ArchitectureDesign/`: Tài liệu kiến trúc phân tầng, sơ đồ dữ liệu, phân tích xung đột hệ thống.
- `Document/MechanicalReports/`: Báo cáo cơ khí, thủy động lực học chân vịt, benchmark thực nghiệm.
- `Document/ErrorAnalysis/`: Báo cáo điều tra nguyên nhân gốc rễ (Root Cause Analysis), debug lỗi hình học CAD/CFD.
- `Document/ProgressReports/`: Báo cáo tiến độ đồ án chuyên ngành, các giai đoạn tích hợp.
- `Document/IllustrativeData/`: Dữ liệu hình ảnh minh họa nghiên cứu, đồ thị đối chứng, biểu đồ kỹ thuật.

### 2.2. Công cụ đọc và trích xuất báo cáo: `inspect_reports.py`
Sử dụng kịch bản được đóng gói kèm skill tại:
`scripts/inspect_reports.py`

#### A. Quét tìm tài liệu báo cáo theo từ khóa trong `Document/`:
```powershell
python ".agents/skills/docfinder/scripts/inspect_reports.py" --query "Runge" --target "Document"
```

#### B. Đọc và trích xuất tóm tắt tệp PDF (kèm đếm trang, tìm ảnh, bảng biểu):
```powershell
python ".agents/skills/docfinder/scripts/inspect_reports.py" --file "Document/ProgressReports/pdf/Bao_Cao_Tien_Do_Do_An_Chuyen_Nganh_PROPCON.pdf" --info
```

#### C. Trích xuất bảng biểu hoặc công thức toán học từ Word DOCX:
```powershell
python ".agents/skills/docfinder/scripts/inspect_reports.py" --file "Document/AlgorithmResearch/doc/Bao_Cao_Doi_Chung_Hieu_Nang_Va_Do_Chinh_Xac_Toi_Uu_Hoa_PROPCON2.5.docx" --extract-tables
```

#### D. Đối soát tính tương thích giữa bản thảo Markdown và bản xuất bản PDF:
```powershell
python ".agents/skills/docfinder/scripts/inspect_reports.py" --diff-check --md "Document/ProgressReports/doc/Bao_Cao_Tien_Do_Chuong_6_Tich_Hop_He_Thong_Va_Kiem_Thu_Tuong_Thich_Cheo.md" --pdf "Document/ProgressReports/pdf/Bao_Cao_Tien_Do_Chuong_6_Tich_Hop_He_Thong_Va_Kiem_Thu_Tuong_Thich_Cheo.pdf"
```

---

## 3. NGUYÊN TẮC BẢO TOÀN VÀ ĐẠO ĐỨC DỮ LIỆU (MANDATORY POLICY)

Theo Điều 1, Điều 3 và Điều 4 của `AGENTS.md`:

1. **CHẾ ĐỘ ĐỌC AN TOÀN TUYỆT ĐỐI (STRICT READ-ONLY):**
   - DocFinder CHỈ được phép đọc, trích xuất, phân loại và lập danh sách.
   - TUYỆT ĐỐI KHÔNG: Chỉnh sửa nội dung báo cáo, ghi đè, xóa, đổi tên hoặc di chuyển tệp gốc.
   - Không tự ý chuyển đổi định dạng hay xuất bản phiên bản mới trừ khi người dùng yêu cầu rõ ràng trong một tác vụ riêng.
2. **TRIỆT TIÊU SUY DIỄN (ZERO HALLUCINATION):**
   - Mọi số liệu kỹ thuật, công thức toán và kết luận đưa ra bắt buộc phải có nguồn chứng thực cụ thể (Đường dẫn tệp, số trang, đề mục, hoặc số bước `step_index` của cuộc trò chuyện).
3. **ĐỊNH DẠNG ĐƯỜNG DẪN CHUẨN:**
   - Tệp vật lý trên máy: Sử dụng cú pháp Markdown chuẩn với scheme `file:///` và dấu gạch chéo xuôi `/`:
     `[Tên_Báo_Cáo.pdf](file:///G:/My%20Drive/PROPCON2.5/Document/ProgressReports/pdf/Tên_Báo_Cáo.pdf)`
   - Cuộc trò chuyện:
     `[Phiên làm việc <id>](conversation://<conversation-id>)`
4. **PHÂN NHÓM BÁO CÁO RÕ RÀNG:**
   - **Nhóm 1: Khớp trực tiếp (Direct Match):** Các tài liệu chuyên đề về đúng từ khóa.
   - **Nhóm 2: Liên quan cao (High Relevance):** Các tài liệu kiểm thử, đánh giá thực nghiệm hoặc chương mục tổng thể.
   - **Nhóm 3: Liên quan bổ sung (Supplementary):** Các tài liệu phân tích cơ sở lý thuyết hoặc dữ liệu hình ảnh phụ trợ.

---

## 4. TÀI LIỆU THAM KHẢO KÈM THEO
- Cấu trúc chi tiết JSONL: [`references/transcript_schema.md`](./references/transcript_schema.md)
- Sơ đồ cây phân loại tài liệu: [`references/report_taxonomy_guide.md`](./references/report_taxonomy_guide.md)
