# Antigravity Conversation Transcripts: Architecture & Schema Reference

Tài liệu tham khảo chuyên sâu về cấu trúc, định dạng và phương pháp khai thác kho nhật ký cuộc trò chuyện (Transcripts) trong hệ sinh thái Google Antigravity.

---

## 1. VỊ TRÍ LƯU TRỮ VẬT LÝ

Toàn bộ các phiên làm việc của Agent trong Antigravity được lưu trữ tại:
```text
<appDataDir>\brain\<conversation-id>\
├── .system_generated\
│   └── logs\
│       ├── transcript.jsonl          # Bản ghi compact (gọn nhẹ, tối ưu tìm kiếm)
│       └── transcript_full.jsonl     # Bản ghi đầy đủ (chứa dữ liệu lớn không bị cắt)
├── learning_proposal.md              # Các artifact được sinh ra (nếu có)
└── scratch\                          # Các tệp nháp / kiểm thử phụ trợ
```

Trên hệ điều hành Windows:
`<appDataDir>` mặc định là `C:\Users\PC\.gemini\antigravity`.

---

## 2. LƯỢC ĐỒ DỮ LIỆU JSON LINES (TRANSCRIPT SCHEMA)

Mỗi tệp `.jsonl` bao gồm các dòng JSON độc lập, mỗi dòng biểu diễn một "bước" (step) trong tiến trình trao đổi giữa Người dùng và Agent.

### Các trường dữ liệu cốt lõi:

| Tên trường | Kiểu dữ liệu | Ý nghĩa kỹ thuật |
| :--- | :--- | :--- |
| `step_index` | `int` | Chỉ số thứ tự của bước trong phiên (bắt đầu từ 0). |
| `source` | `str` | Nguồn phát sinh hành động (`USER_EXPLICIT`, `MODEL`, `SYSTEM`). |
| `type` | `str` | Phân loại bước: `USER_INPUT`, `PLANNER_RESPONSE`, `SUBAGENT_RESPONSE`. |
| `status` | `str` | Trạng thái thực thi (`DONE`, `ERROR`, `RUNNING`). |
| `created_at` | `str` (ISO 8601) | Mốc thời gian chính xác dạng UTC (ví dụ: `2026-10-27T14:40:00Z`). |
| `content` | `str` | Nội dung văn bản (lời nhắn của người dùng hoặc phản hồi của Agent). |
| `thinking` | `str` | Quá trình suy luận nội bộ (Chain-of-Thought) của Agent. |
| `tool_calls` | `list[dict]` | Danh sách các công cụ đã được Agent gọi, bao gồm tên công cụ và đối số. |
| `truncated_fields`| `list[str]` | Danh sách các trường bị cắt ngắn trong `transcript.jsonl` (ví dụ `["content"]`, `["tool_calls"]`). |

---

## 3. NGUYÊN TẮC GIẢI TRUY VẤN VĂN BẢN ĐẦY ĐỦ (TRUNCATION RESOLUTION)

1. **Ưu tiên quét nhanh trên `transcript.jsonl`:**
   - Luôn bắt đầu duyệt và đối chiếu từ khóa trên tệp `transcript.jsonl` vì dung lượng nhỏ gọn, tốc độ I/O nhanh hơn gấp hàng chục lần.
2. **Hồi phục dữ liệu bị cắt ngắn bằng `transcript_full.jsonl`:**
   - Khi trường cần đọc (như `content` hoặc `tool_calls`) nằm trong mảng `truncated_fields`, **chỉ đọc đúng dòng có cùng `step_index`** tương ứng trong `transcript_full.jsonl`.
   - Tránh nạp toàn bộ tệp `transcript_full.jsonl` vào bộ nhớ nếu tệp có dung lượng hàng trăm Megabyte.

---

## 4. QUY CHUẨN ĐƯỜNG DẪN LIÊN KẾT HỘI THOẠI (CONVERSATION LINKS)

Theo chuẩn Antigravity IDE, để người dùng có thể nhấp trực tiếp vào kết quả tìm kiếm và mở ngay phiên làm việc tương ứng trong giao diện, Agent **bắt buộc sử dụng giao thức `conversation://`**:

```markdown
[Phiên làm việc <conversation-id>](conversation://<conversation-id>)
```

Ví dụ thực tế:
`[Phiên thiết kế SpaceClaim Domain 3c24c29f](conversation://3c24c29f-5c7d-4aef-985d-cbda021f09f9)`
