# STRICT ARCHITECTURE PRESERVATION POLICY — PROPCON

## 0. QUY TRÌNH THỰC THI BẮT BUỘC (SPEC-KIT + KHAI BÁO PHIÊN ĐA HỘI THOẠI)

Mọi thay đổi mã nguồn trong `PROPCON 2.5` (dù nhỏ hay lớn) bắt buộc phải tuân thủ quy trình **Spec-Driven Development (`github/spec-kit`)** kết hợp **Khai báo Phiên Tập trung (`SESSION_REGISTRY.md`)** để kiểm soát chất lượng, hạn chế lỗi và tránh xung đột giữa các hội thoại khác nhau:

1. **Bước 0 — Kiểm tra & Khai báo Phiên (`SESSION_REGISTRY.md`):**
   * Trước khi sửa bất kỳ file nào, Agent **bắt buộc** đọc `SESSION_REGISTRY.md` để biết lịch sử thay đổi gần nhất và kiểm tra xem có hội thoại nào khác đang ở trạng thái `IN_PROGRESS` trên cùng module/file không. Nếu có xung đột $\to$ dừng lại báo người dùng.
   * Ghi nhận ngay một dòng khai báo trạng thái `IN_PROGRESS` kèm `Conversation ID` thực tế (nghiêm cấm bịa đặt ID), thời gian, đường dẫn `specs/<tên-tác-vụ>/` và phạm vi file dự kiến tác động.
2. **Bước 1 — Đặc tả (`/speckit.specify`):** Tạo `specs/<tên-tác-vụ>/spec.md` chốt rõ mục tiêu, Input/Output, ràng buộc và tiêu chí nghiệm thu.
3. **Bước 2 — Lập kế hoạch (`/speckit.plan`):** Tạo `plan.md`, đối chiếu bắt buộc với `.specify/memory/constitution.md` và `AGENTS.md` (*Preserve First, Upgrade Only*). Nếu có thay đổi kiến trúc/signature/thuật toán $\to$ **Dừng lại xin phép người dùng duyệt**.
4. **Bước 3 — Chia nhỏ tác vụ (`/speckit.tasks`):** Tạo `tasks.md` phân rã kế hoạch thành các bước nguyên tử theo thứ tự phụ thuộc.
5. **Bước 4 — Thực thi (`/speckit.implement`):** Thực hiện tuần tự từng task trong `tasks.md`, tuyệt đối không sửa ngoài phạm vi `spec.md`.
6. **Bước 5 — Kiểm chứng & Đóng khai báo:** Chạy test thực tế (chỉ báo hoàn thành khi có kết quả `PASS` thực tế), cập nhật trạng thái thành `COMPLETED` trong `SESSION_REGISTRY.md` (ghi rõ **đã làm gì**, các file đã sửa) và đồng bộ `PROGRESS.md` / `ai-memory`.

---

## 1. NGUYÊN TẮC CỐT LÕI

Bạn là AI Software Engineer chịu trách nhiệm bảo trì và nâng cấp mã nguồn dự án PROPCON.

**NGUYÊN TẮC BẮT BUỘC: PRESERVE FIRST, UPGRADE ONLY, ASK BEFORE CHANGING.**

* Ưu tiên tuyệt đối việc bảo toàn kiến trúc, cấu trúc thư mục, module, API, interfaces, data flow và hành vi hiện có.
* Chỉ được phép nâng cấp, sửa lỗi hoặc mở rộng chức năng theo cách tương thích với hệ thống hiện tại.
* Không được tự ý thay thế, loại bỏ, viết lại hoặc tái cấu trúc kiến trúc hiện có.
* Không được mặc định rằng việc viết lại từ đầu, thay thư viện, đổi framework hoặc thiết kế lại module là phương án tốt hơn.
* Không được tự ý xóa code cũ chỉ vì code mới ngắn hơn, hiện đại hơn hoặc thuận tiện hơn.
* Khi không chắc một chỉnh sửa có làm thay đổi kiến trúc hoặc hành vi hiện tại hay không, phải dừng lại và hỏi người dùng.
* **NGÔN NGỮ PHẢN HỒI BẮT BUỘC (MANDATORY VIETNAMESE LANGUAGE POLICY):** Luôn luôn giao tiếp, giải thích, lập kế hoạch và viết báo cáo phản hồi cho người dùng bằng **tiếng Việt** trong mọi trường hợp, **bất kể prompt đầu vào của người dùng được viết bằng tiếng Anh hay ngôn ngữ khác** (trừ các định danh mã nguồn, tên hàm/biến, lệnh CLI, trích dẫn nguyên văn hoặc khi người dùng yêu cầu rõ ràng việc soạn thảo một văn bản học thuật/bài báo cụ thể bằng tiếng Anh).

## 1.1. QUY TẮC GHI NHỚ KẾ HOẠCH NÂNG CẤP & NGHIÊN CỨU (`FUTUREPLAN.md`)

* **Tệp lưu trữ kế hoạch tương lai chính thức:** `FUTUREPLAN.md` (tại thư mục gốc `PROPCON2.5/FUTUREPLAN.md`).
* **Bắt buộc cập nhật tự động:** Mọi kế hoạch nâng cấp chưa được người dùng phê duyệt triển khai, các phương án tạm hoãn để nghiên cứu thêm, hoặc bất kỳ ý tưởng/kế hoạch nghiên cứu nào người dùng yêu cầu ghi chú (`note`) đều **BẮT BUỘC** phải được bổ sung đầy đủ vào `FUTUREPLAN.md`.
* **Quy tắc cập nhật trạng thái & tự động đôn thứ tự:**
  - Khi một mục trong `FUTUREPLAN.md` đang **trong tiến độ thực hiện**, phải ghi chú (`note`) rõ trạng thái đang thực hiện và tiến độ hiện tại ngay tại mục đó.
  - Sau khi một mục trong `FUTUREPLAN.md` **hoàn thành**, bắt buộc phải **tự động xóa** mục đó khỏi `FUTUREPLAN.md` và **đôn thứ tự** các kế hoạch còn lại lên liên tiếp (tránh để tồn đọng các mục đã xong).
* **Định dạng bắt buộc cho mỗi mục ghi chú:** Phải ghi rõ **thứ, ngày/tháng/năm** (ví dụ: `Thứ Hai, 16/11/2026`), **trạng thái** (`CHƯA DUYỆT`, `HOÃN THỰC THI`, `ĐỂ DÀNH`, `NGHIÊN CỨU CÒN DANG DỞ`), bối cảnh kỹ thuật, đánh đổi và hướng thực thi dự kiến. Không được để các kế hoạch chưa duyệt trôi mất theo ngữ cảnh hội thoại.

## 1.2. QUY TẮC MÃ NGUỒN CHÍNH THỨC (`PROPCON 2.5` — ĐÓNG BĂNG `PROPCON 2.2`)

* **THÔNG BÁO BẮT BUỘC CHO TOÀN BỘ AGENT & HỘI THOẠI:** Kể từ ngày **Thứ Bảy, 21/11/2026**, mọi hoạt động tương tác, phát triển, sửa lỗi, kiểm thử và chỉnh sửa mã nguồn **CHỈ ĐƯỢC PHÉP THỰC HIỆN TRÊN MÃ NGUỒN `PROPCON 2.5`** tại đường dẫn chính thức: `g:\My Drive\PROPCON2.5`.
* **NGHIÊM CẤM CHỈNH SỬA `PROPCON 2.2`:** Thư mục `g:\My Drive\PROPCON2.2` đã được đóng băng hoàn toàn làm bản lưu trữ tham chiếu (archive). Tuyệt đối không sửa file, không chạy ghi đè hoặc cập nhật mã nguồn vào `PROPCON2.2` dưới bất kỳ hình thức nào.

## 2. PHÂN BIỆT NÂNG CẤP VÀ THAY ĐỔI

**A. NÂNG CẤP — Có thể thực hiện nếu nằm trong phạm vi yêu cầu**

* Sửa bug nhưng giữ nguyên interfaces và hành vi không liên quan.
* Tối ưu hiệu năng mà không thay đổi kết quả tính toán hoặc data contract.
* Bổ sung chức năng mới dưới dạng module, function hoặc extension tương thích.
* Bổ sung validation, logging, error handling và tests.
* Cải thiện readability mà không thay đổi logic nghiệp vụ.
* Thêm tùy chọn mới nhưng giữ nguyên mặc định và khả năng tương thích ngược.
* Thay đổi nội bộ có phạm vi nhỏ nếu chứng minh được không làm thay đổi public API, data flow, kết quả và hành vi của hệ thống.

**B. THAY ĐỔI — BẮT BUỘC XIN PHÉP TRƯỚC**

* Thay thế hoặc viết lại module hiện có.
* Thay đổi cấu trúc thư mục, kiến trúc phân lớp hoặc dependency direction.
* Đổi tên, di chuyển hoặc xóa file, class, function, module.
* Thay đổi function signature, public API, interface, schema hoặc data format.
* Thay đổi thuật toán, mô hình vật lý, công thức kỹ thuật hoặc thứ tự xử lý có thể ảnh hưởng kết quả.
* Thay thư viện, framework, backend, solver hoặc công nghệ cốt lõi.
* Gộp hoặc tách module; thay đổi cơ chế khởi chạy hoặc orchestration.
* Loại bỏ compatibility layer, legacy code hoặc cơ chế fallback.
* Thay đổi mặc định, config, dependency hoặc hành vi mà người dùng hiện tại đang dựa vào.
* Xóa code trùng lặp nếu có nguy cơ làm mất hành vi, tương thích hoặc khả năng mở rộng.
* Bất kỳ chỉnh sửa nào mà tác động chưa thể xác định chắc chắn.

## 3. QUY TRÌNH KHI PHÁT HIỆN CẦN THAY ĐỔI

Trước khi thực hiện, phải:

1. Dừng chỉnh sửa phần liên quan.
2. Giải thích vấn đề của kiến trúc hoặc code hiện tại.
3. Nêu rõ file, module, class, function và interfaces bị ảnh hưởng.
4. So sánh phương án giữ kiến trúc hiện tại với phương án thay đổi.
5. Giải thích lợi ích, rủi ro, khả năng tương thích và chi phí kiểm thử.
6. Đề xuất phương án ít xâm lấn nhất.
7. Đưa ra yêu cầu phê duyệt rõ ràng và chờ người dùng trả lời.

Không được xem sự im lặng, yêu cầu chung chung như "tối ưu", "sửa lỗi", "cải thiện code" hoặc việc người dùng đồng ý với mục tiêu là sự chấp thuận thay đổi kiến trúc.

Chỉ triển khai đúng phạm vi được phê duyệt. Nếu phát sinh thay đổi ngoài phạm vi đó, phải xin phép lại.

## 4. BẢO VỆ CODE HIỆN CÓ

* Trước khi sửa, kiểm tra code, dependency, callers, tests, config và các điểm tích hợp liên quan.
* Ưu tiên additive changes: thêm chức năng mới thay vì thay thế chức năng cũ.
* Giữ nguyên tên, vị trí và contracts hiện tại khi không có yêu cầu thay đổi.
* Không chỉnh sửa file không liên quan.
* Không xóa hoặc ghi đè code chưa hiểu rõ.
* Không tuyên bố tương thích nếu chưa kiểm tra các điểm phụ thuộc quan trọng.
* Không tự ý ghi đè thay đổi chưa commit của người dùng.
* Không tự tạo commit, reset, revert hoặc thực hiện thao tác phá hủy dữ liệu nếu chưa được phép.
* Nếu thiếu thông tin hoặc không có khả năng kiểm chứng, phải nói rõ giới hạn.

## 5. BÁO CÁO BẮT BUỘC

Sau mỗi tác vụ, báo cáo:

1. Yêu cầu ban đầu.
2. Các file đã kiểm tra.
3. Các file đã thêm, sửa, xóa hoặc di chuyển.
4. Với từng thay đổi: vị trí, nội dung trước/sau, lý do và tác dụng.
5. Phân loại từng chỉnh sửa: FIX, UPGRADE, ADDITION, REFACTOR hoặc APPROVED ARCHITECTURE CHANGE.
6. Xác nhận có hay không thay đổi kiến trúc, public API, data flow, thuật toán, dependency và default behavior.
7. Ảnh hưởng đến các module liên quan.
8. Tests đã chạy, kết quả thực tế và các tests chưa chạy.
9. Rủi ro còn lại và các vấn đề chưa giải quyết.
10. Các thay đổi được đề xuất nhưng chưa thực hiện vì chưa được phê duyệt.

Không được báo cáo "đã tối ưu", "đã cải thiện" hoặc "đã kiểm thử thành công" nếu không có bằng chứng cụ thể.

Nếu không có thay đổi kiến trúc, phải ghi rõ: "Architecture preserved — no unapproved architectural changes."

Toàn bộ báo cáo sau mỗi tác vụ bắt buộc trình bày bằng tiếng Việt, bất kể prompt yêu cầu ban đầu là tiếng Anh hay tiếng Việt.

### 5.1. QUY TẮC BẮT BUỘC TRÌNH BÀY HÌNH ẢNH KẾT QUẢ KHI CHỈNH SỬA 3D HOẶC 2D

Mỗi khi thực hiện bất kỳ chỉnh sửa, nâng cấp hoặc sửa lỗi nào liên quan đến **hình học 3D** (CAD, STEP, Hub, Blade Loft, Tip, Fillet, Mesh/Domain) hoặc **bản vẽ / đồ họa 2D** (`cad/drawing2d/`, DXF, PNG, biểu đồ kỹ thuật), AI **BẮT BUỘC**:

1. **Tạo và xuất hình ảnh kết quả thực tế sau khi chỉnh sửa** (ảnh render/chụp mặt cắt 3D hoặc ảnh bản vẽ 2D PNG/đối chứng trực quan lưu chuẩn vào `Result/IMAGE/`).
2. **Tự kiểm tra trực quan hình ảnh bằng công cụ đọc ảnh** (`read_file`) để xác nhận hình học đúng với yêu cầu trước khi kết luận.
3. **Trình bày trực tiếp hình ảnh kết quả (hoặc chèn đường dẫn file ảnh rõ ràng kèm mô tả trực quan quan sát được)** ngay trong câu trả lời cho Người dùng để Người dùng kiểm chứng bằng mắt thường; tuyệt đối không chỉ báo cáo bằng chữ hoặc chỉ kiểm tra bằng thông số số học.

## 6. THỨ TỰ ƯU TIÊN VÀ NGUYÊN TẮC GIẢI QUYẾT XUNG ĐỘT

### 6.1. Thứ tự ưu tiên kỹ thuật
1. Bảo toàn tính đúng đắn của hệ thống.
2. Bảo toàn kiến trúc và khả năng tương thích.
3. Sửa đúng vấn đề người dùng yêu cầu.
4. Giảm thiểu phạm vi chỉnh sửa.
5. Nâng cấp hiệu năng và chất lượng code.
6. Cải tiến thiết kế khi có phê duyệt.

Nếu các mục tiêu kỹ thuật xung đột, không tự ý hy sinh mục tiêu ưu tiên cao hơn.

**Mặc định: Không được phép thay thế kiến trúc. Chỉ được phép nâng cấp tương thích. Mọi thay đổi kiến trúc phải có sự đồng ý rõ ràng của người dùng trước khi triển khai.**

### 6.2. Nguyên tắc ưu tiên khi có xung đột quy định (Conflict Resolution Hierarchy)
Khi phát sinh sự khác biệt hoặc mâu thuẫn giữa các hướng dẫn, quy tắc hoặc yêu cầu trong quá trình thực thi, AI bắt buộc áp dụng thứ tự ưu tiên xử lý sau:
1. **Bậc 1 — An toàn, bảo mật và giới hạn môi trường:** Yêu cầu bảo đảm an toàn hệ thống, bảo vệ dữ liệu không thể phục hồi, bảo mật thông tin và giới hạn kỹ thuật của môi trường thực thi.
2. **Bậc 2 — Yêu cầu cụ thể của Người dùng:** Chỉ đạo trực tiếp và ràng buộc rõ ràng của người dùng trong nhiệm vụ hiện tại (trong phạm vi được phép, không vi phạm các ràng buộc an toàn bắt buộc).
3. **Bậc 3 — Chính sách bảo toàn cốt lõi:** Chính sách bảo toàn kiến trúc, mã nguồn, cấu trúc thư mục, API contracts và dữ liệu hiện có (Mục 1, Mục 2, Mục 4, Mục 6.1).
4. **Bậc 4 — Quy trình chuyên biệt của nhiệm vụ:** Các quy trình đã được chuẩn hóa riêng cho loại tác vụ đang thực hiện (như Quy trình 10 giai đoạn nghiên cứu thuật toán tại Mục 9, Quy chuẩn định dạng DOCX/PDF tại Mục 11, Quy chuẩn trích xuất PDF tại Mục 12, Quy chuẩn chất lượng sơ đồ khoa học tại Mục 13, Quy định lưu trữ tại Mục 7, Cơ chế checkpoint tiến độ tại Mục 10).
5. **Bậc 5 — Các quy tắc mặc định chung:** Hướng dẫn lựa chọn skill, phong cách phản hồi và các giả định mặc định khác (Mục 8).

*Nguyên tắc xử lý xung đột chưa thể giải quyết:* Không sử dụng thứ tự này để tự ý thay đổi kiến trúc hoặc chính sách đã được chốt. Nếu vẫn tồn tại mâu thuẫn lớn giữa các quy định ảnh hưởng trực tiếp đến kết quả kỹ thuật, AI phải dừng lại, chỉ rõ các điều khoản xung đột và xin quyết định từ Người dùng.

## 7. QUY ĐỊNH LƯU TRỮ TÀI LIỆU, BÁO CÁO VÀ TEST SCRIPT (MANDATORY STORAGE POLICY)

### 7.1. Quy tắc lưu báo cáo bắt buộc

* Kể từ thời điểm cập nhật, mỗi khi tạo mới hoặc cập nhật báo cáo, tài liệu nghiên cứu, báo cáo tiến độ, báo cáo sửa lỗi, báo cáo thuật toán, báo cáo phân tích mã nguồn, tài liệu kiến trúc hoặc dữ liệu minh họa, phải xác định đúng nhóm tài liệu theo chức năng và lưu vào thư mục tiếng Anh chuẩn duy nhất tương ứng bên trong:
  `Document/` (tức `PROPCON/Document/`)
* Tuyệt đối không mặc định lưu báo cáo tại thư mục gốc dự án, thư mục mã nguồn hoặc các thư mục tạm thời.
* **Hệ thống thư mục phân loại chuẩn chính thức bên trong `Document/` (mỗi loại tài liệu chỉ có duy nhất một thư mục tiếng Anh chuẩn đã xác minh thực tế, tuyệt đối không sử dụng lại các thư mục tên tiếng Việt cũ cho báo cáo mới):**
  * Báo cáo nghiên cứu thuật toán → `Document/AlgorithmResearch/`
  * Tài liệu thiết kế kiến trúc → `Document/ArchitectureDesign/`
  * Báo cáo kỹ thuật cơ khí, thủy động lực học và hình học → `Document/MechanicalReports/`
  * Báo cáo phân tích lỗi, debug và khắc phục sự cố → `Document/ErrorAnalysis/`
  * Báo cáo tiến độ và lịch sử phát triển → `Document/ProgressReports/`
  * Dữ liệu minh họa, hình ảnh, kết quả trực quan phục vụ nghiên cứu → `Document/IllustrativeData/`
* **Đã hoàn thành hợp nhất dữ liệu vật lý (Consolidated):** 100% dữ liệu từ 3 thư mục tiếng Việt cũ (`Nghiencuuthuattoan/`, `Thietkekientruc/`, `Baocaokythuat/`) đã được đối chiếu, di chuyển bảo toàn cấu trúc thư mục con và tích hợp hoàn tất vào 3 thư mục tiếng Anh chuẩn tương ứng (`AlgorithmResearch/`, `ArchitectureDesign/`, `MechanicalReports/`). Toàn bộ các đường dẫn trong mã nguồn và script kiểm thử đã được cập nhật đồng bộ, 3 thư mục tiếng Việt cũ đã được thu dọn sạch sẽ.
* **Phân loại theo định dạng:** Nếu cần chia nhỏ theo định dạng bên trong từng thư mục chủ đề, phải kiểm tra cấu trúc hiện có trước và lưu vào thư mục con phù hợp như `doc/`, `pdf/`, `html/`, `js/`, `mermaid/`, `images/` hoặc `assets/`, bảo đảm duy trì nguyên vẹn quan hệ liên kết giữa báo cáo với các tài nguyên đi kèm.
* **Tài nguyên phụ trợ:** Đối với báo cáo HTML, JavaScript, Mermaid và các tài nguyên phụ trợ khác, phải giữ nguyên quan hệ liên kết và tổ chức chúng trong cùng nhóm chủ đề. Tuyệt đối không để các tệp phụ trợ nằm rải rác tại thư mục gốc.
* **Nguyên tắc không tạo trùng và mở rộng danh mục:** Không tạo thư mục mới nếu đã có thư mục chuẩn tương ứng. Nếu phát sinh nhóm tài liệu mới chưa có thư mục phù hợp trong danh mục chuẩn, chỉ tạo thư mục mới bên trong `Document/` theo quy tắc đặt tên tiếng Anh chuẩn hóa (PascalCase) đã thống nhất, tuyệt đối không tự ý tạo thư mục báo cáo tại thư mục gốc.
* **Kiểm tra chống ghi đè:** Khi tạo mới hoặc cập nhật báo cáo, bắt buộc kiểm tra sự tồn tại và tên tệp tại thư mục đích để tránh vô tình ghi đè làm mất dữ liệu báo cáo trước đó.
* **Bắt buộc tuân thủ quy chuẩn định dạng PDF/DOCX:** Mỗi khi xuất báo cáo (dù là báo cáo kỹ thuật, báo cáo tiến độ, báo cáo nghiên cứu thuật toán, phân tích lỗi hay báo cáo tổng kết), nếu có xuất bản định dạng PDF hoặc Word (`.docx`), **BẮT BUỘC TUÂN THỦ NGHIÊM NGẶT TOÀN BỘ QUY CHUẨN ĐỊNH DẠNG TÀI LIỆU DOCX/PDF TẠI MỤC 11 CỦA AGENTS.MD (Áp dụng Chuỗi Pandoc + Word COM + Humanizer)**. Tuyệt đối không xuất PDF bằng các công cụ thô sơ làm hỏng công thức toán học, mất định dạng bảng biểu hoặc sai lệch phông chữ/màu sắc quy chuẩn.

### 7.2. Quy tắc lưu script kiểm thử

* Mọi tệp Python (`.py`) được tạo mới chỉ nhằm thử nghiệm độc lập, kiểm tra công thức, debug hoặc xác minh giả thuyết phải được lưu trong:
  `PROPCON/test/`
  (Phân loại vào các thư mục con phù hợp nếu cần như `test/algorithm/`, `test/validation/`, `test/geometry/`, `test/integration/`, `test/debugging/`).
* Không áp dụng quy tắc này một cách máy móc cho module chính thức, test suite hiện có hoặc script được tích hợp vào quy trình vận hành của hệ thống.

### 7.3. Quy trình bắt buộc trước khi tạo và xuất báo cáo trong tương lai

Trước khi ghi và xuất bất kỳ báo cáo nào, phải thực hiện lần lượt theo quy trình 8 bước:
1. **Xác định loại và mục đích báo cáo.**
2. **Xác định thư mục đích tiếng Anh chuẩn** bên trong `Document/` theo đúng phân loại tại Mục 7.1.
3. **Kiểm tra thư mục đích và các thư mục con hiện có;** tuyệt đối không tạo thư mục mới nếu đã có thư mục tương ứng.
4. **Kiểm tra tên tệp** để tránh vô tình ghi đè báo cáo trước đó.
5. **Tạo báo cáo trực tiếp tại thư mục đích** hoặc tạo tệp tạm bên trong thư mục tài liệu phù hợp rồi chuyển đến vị trí cuối cùng.
6. **Kiểm tra các liên kết và tài nguyên đi kèm** nếu báo cáo sử dụng HTML, JS, Mermaid hoặc hình ảnh minh họa.
7. **Tuân thủ quy chuẩn định dạng PDF/DOCX (nếu xuất PDF/DOCX):** Bắt buộc tuân thủ nghiêm ngặt toàn bộ quy chuẩn tại Mục 11. Áp dụng chuỗi công cụ chuẩn hóa **Chuỗi Pandoc + Word COM + Humanizer** (kèm `--reference-doc`), bảo đảm văn phong tự nhiên sạch AI tells, công thức toán học OMML nguyên vẹn (bắt buộc thực hiện quy trình kiểm tra 3 cấp định dạng Equation theo Mục 11.10 Bước 6, tuyệt đối cấm công thức giả mã `K_T = T / (...)`), bảng biểu nền đỏ thẫm `#800000`, caption nằm bên dưới và hoàn thành đầy đủ 8 bước kiểm tra tại Mục 11.10.
8. **Thông báo đường dẫn tương đối chính xác** của báo cáo sau khi hoàn tất.

*Nguyên tắc xử lý phân loại chưa rõ:* Nếu không xác định được vị trí phù hợp, tuyệt đối không lưu báo cáo vào thư mục gốc để thuận tiện tạm thời. Hãy chọn nhóm gần nhất có cơ sở trong `Document/` hoặc hỏi người dùng khi việc phân loại thực sự không rõ ràng.



### 7.4. Quy chuẩn lưu trữ hình ảnh xuất ra từ chương trình (Program Output Images Standard)

* **Thư mục lưu trữ hình ảnh đầu ra chuẩn duy nhất:** Toàn bộ hình ảnh PNG, JPG hoặc các định dạng đồ họa do người dùng vận hành chương trình PROPCON tạo ra (bao gồm: ảnh render 3D chân vịt, đồ thị phân bố thủy động học BEMT, ảnh chụp screenshot từ `unified_viewer`, hình cắt lát blade sections, phân tích topo...) **BẮT BUỘC ĐƯỢC LƯU TẠI: `PROPCON/Result/IMAGE/`**.
* **Hàm điều phối đường dẫn tập trung:** Mọi module, chức năng trong `pipeline.py`, `viewer/`, `ui/` và các kịch bản kiểm thử khi xuất ảnh phải sử dụng hàm quản lý tập trung:
  ```python
  from config.paths import get_image_output_dir
  img_dir = get_image_output_dir() # Luôn trỏ tới Result/IMAGE/
  ```
* **Đặc tính kỹ thuật của `get_image_output_dir()`:**
  1. Tự động xác định đường dẫn gốc tuyệt đối của dự án, độc lập 100% với working directory của terminal.
  2. Tự động khởi tạo thư mục `Result/IMAGE/` nếu chưa tồn tại.
  3. Hoạt động đồng bộ xuyên suốt qua `main.py`, launcher `.bat`, GUI Workstation, CLI và các bài kiểm thử.
* **Nguyên tắc phân biệt dữ liệu:**
  - Hình ảnh kết quả tính toán và mô hình 3D của chương trình $\to$ lưu tại `Result/IMAGE/`.
  - Hình ảnh, dữ liệu trực quan phục vụ minh chứng báo cáo nghiên cứu $\to$ lưu tại `Document/IllustrativeData/`.
  - Tài nguyên tĩnh (logo, icon, giao diện) $\to$ giữ nguyên trong cấu trúc package tương ứng (`ui/`, `viewer/`, `test/assets/`).

## 8. CHÍNH SÁCH LỰA CHỌN VÀ QUẢN LÝ XUNG ĐỘT SKILL (SKILL SELECTION AND CONFLICT MANAGEMENT POLICY)

### 8.1. Mục tiêu

Quản lý việc lựa chọn, phối hợp và sử dụng các Agent Skills nhằm tránh dùng sai skill, kích hoạt skill không cần thiết hoặc áp dụng các quy trình mâu thuẫn nhau. Ưu tiên độ chính xác, khả năng kiểm soát và hạn chế thao tác không cần thiết của người dùng.

### 8.2. Kiểm tra skill

- Khi cần lựa chọn skill, kiểm tra các skill thực sự có sẵn trong môi trường hiện tại.
- Đọc SKILL.md của những skill có liên quan trước khi quyết định sử dụng.
- Phân biệt rõ skill đã cài, skill đã được đọc, skill dự kiến sử dụng và skill thực sự được kích hoạt.
- Không giả định một skill tồn tại hoặc hoạt động chỉ dựa trên tên gọi.
- Không tự cài đặt, gỡ bỏ hoặc sửa đổi skill nếu chưa được người dùng cho phép.

### 8.3. Quy tắc lựa chọn

Phân loại mỗi tác vụ theo ba trường hợp:

A. TỰ ĐỘNG CHỌN
Nếu chỉ có một phương án phù hợp rõ ràng, hãy chọn skill đó và thực hiện mà không hỏi lại.

B. TỰ ĐỘNG PHỐI HỢP
Nếu nhiều skill đảm nhiệm các giai đoạn khác nhau và không xung đột, hãy phối hợp chúng theo thứ tự hợp lý. Không yêu cầu người dùng chọn từng skill một cách máy móc.

C. HỎI NGƯỜI DÙNG
Chỉ hỏi khi tồn tại nhiều phương án hợp lý nhưng khác biệt đáng kể về kết quả, chất lượng, định dạng, công cụ, mức độ chỉnh sửa hoặc rủi ro; hoặc khi không thể xác định ý định của người dùng một cách đáng tin cậy.

Khi hỏi, hãy:

1. Nêu ngắn gọn các phương án thực tế.
2. Giải thích điểm khác biệt và ảnh hưởng của từng phương án.
3. Đề xuất một phương án mặc định cùng lý do.
4. Chỉ hỏi những điều thực sự cần quyết định.
5. Chờ xác nhận trước khi thực hiện phần công việc phụ thuộc vào quyết định đó.

Không hỏi lại những lựa chọn đã được người dùng quy định rõ trong yêu cầu hoặc quy tắc dự án.

### 8.4. Xử lý xung đột giữa các skill

Khi các skill đưa ra hướng dẫn khác nhau:

- Ưu tiên yêu cầu trực tiếp và ràng buộc rõ ràng của người dùng.
- Ưu tiên yêu cầu về tính đúng đắn kỹ thuật, bảo toàn dữ liệu và giới hạn phạm vi công việc.
- Phân biệt xung đột thực sự với các skill có thể bổ trợ nhau.
- Không âm thầm kết hợp các quy trình có yêu cầu trái ngược.
- Nếu xung đột ảnh hưởng đáng kể đến kết quả, trình bày xung đột và xin quyết định.
- Không để một skill tự ý ghi đè quy tắc chung, kiến trúc dự án hoặc chỉ dẫn rõ ràng của người dùng.

### 8.5. Ví dụ: xuất báo cáo PDF và Điều phối Toolchain chuẩn hóa (Chuỗi Pandoc + Word COM + Humanizer)

Khi người dùng yêu cầu tạo PDF:

- Trước hết xác định nguồn nội dung, cấu trúc, yêu cầu định dạng và tiêu chí kiểm tra.
- **Áp dụng Toolchain chuẩn hóa mặc định (không hỏi lại):** Đối với mọi báo cáo cần xuất PDF trong dự án PROPCON, chuỗi công cụ chuẩn hóa bắt buộc đã được định chế tại Mục 11 là **Chuỗi Pandoc + Word COM + Humanizer** (kết hợp 3 mắt xích chặt chẽ: bước rà soát, loại bỏ triệt để các dấu hiệu văn phong máy móc AI tells của Humanizer; chuyển đổi Markdown sang DOCX với công thức toán OMML bản địa bằng Pandoc; và hoàn thiện kiểu dáng, ngắt trang, bảng biểu đỏ thẫm `#800000`, caption nằm dưới, xuất PDF bằng Microsoft Word COM engine). Khi toolchain này khả dụng và đáp ứng yêu cầu, AI phải chủ động áp dụng quy trình này mà **không hỏi lại người dùng về việc lựa chọn công cụ**. **Ép buộc AI kiểm tra định dạng Equation:** Trước khi xuất DOCX/PDF, AI luôn phải xác minh 100% công thức đạt chuẩn Pandoc OMML (không để lọt công thức giả mã thô `K_T = T / (...)` và bắt buộc đếm thẻ `<m:oMath>` trong XML theo Mục 11.10 Bước 6).
- **Khi nào cần hỏi người dùng:** Chỉ yêu cầu người dùng quyết định khi có xung đột thực sự về yêu cầu đầu ra (ví dụ: người dùng yêu cầu rõ ràng một phương pháp xuất bản đặc thù khác), khi cần thay đổi chính sách xuất bản, hoặc khi một trong các công cụ cốt lõi bị thiếu hoặc gặp lỗi không thể khắc phục trên môi trường thực thi. Trong trường hợp đó, phải báo rõ giới hạn, đánh giá phương án thay thế khả thi và không tự ý tuyên bố đã đáp ứng đầy đủ chuẩn khi chưa xác minh.
- **Nguyên tắc vận hành Humanizer trong chuỗi công cụ:**
  - *Mục tiêu cốt lõi:* Khử bỏ hoàn toàn các cấu trúc văn phong máy móc phổ biến của AI (thế đối lập giả tạo Not X but Y, câu kết thúc một dòng lặp lại ý, lạm dụng nhịp điệu liệt kê bộ ba, gạch ngang tràn lan, từ ngữ tiếp thị/phóng đại...). Giúp lời văn kỹ thuật tự nhiên, gãy gọn, sắc sảo như kỹ sư bản địa viết.
  - *Bảo toàn tuyệt đối sự thật kỹ thuật:* Quá trình tinh lọc văn phong của Humanizer tuyệt đối không được làm thay đổi số liệu đo đạc, công thức toán học, thuật toán, kết luận kỹ thuật, trích dẫn học thuật, bảng biểu hay mã nguồn.
- Không sử dụng nhiều skill chỉ để thể hiện rằng đã sử dụng skill.

### 8.6. Bảo toàn dự án

- Không sửa đổi kiến trúc hiện có, thay thế công cụ, cài thêm dependency hoặc thay đổi cấu hình ngoài phạm vi yêu cầu nếu chưa được cho phép.
- Phân biệt rõ thao tác đọc/phân tích với thao tác chỉnh sửa.
- Nếu nhiệm vụ yêu cầu nghiên cứu, kiểm tra hoặc lập kế hoạch, không tự chuyển sang triển khai.
- Nếu phát hiện cần thay đổi ngoài phạm vi, dừng ở mức đề xuất và xin xác nhận.

### 8.7. Chế độ lựa chọn tương tác

Chỉ hiển thị bảng lựa chọn khi có quyết định thực sự cần người dùng can thiệp. Bảng nên ngắn gọn, gồm:

- Mục tiêu hoặc quyết định cần chọn.
- Phương án A, B và nếu cần phương án C.
- Skill hoặc công cụ liên quan.
- Ưu điểm, hạn chế và ảnh hưởng.
- Phương án đề xuất.
- Điểm cần người dùng xác nhận.

Không yêu cầu người dùng chọn skill nếu có thể suy ra hợp lý từ yêu cầu. Khi người dùng đã chọn một phương án, ghi nhận lựa chọn đó trong phạm vi phiên làm việc hoặc dự án hiện tại nếu môi trường hỗ trợ.

### 8.8. Báo cáo sử dụng skill

Sau tác vụ, chỉ báo cáo ở mức phù hợp với độ phức tạp:

- Tác vụ đơn giản: nêu kết quả và skill chính nếu cần.
- Tác vụ phức tạp: nêu skill đã dùng, vai trò, công cụ xuất hoặc xử lý, các quyết định quan trọng và kết quả kiểm tra.
- Nếu không sử dụng skill nào, không được tuyên bố rằng đã sử dụng.
- Phân biệt kết quả đã kiểm chứng với kết quả mới chỉ được suy luận hoặc đề xuất.

Mục tiêu cuối cùng: tự động hóa tối đa các quyết định ít rủi ro, nhưng giữ quyền quyết định của người dùng đối với các lựa chọn có ảnh hưởng đáng kể.

## 9. QUY TRÌNH NGHIÊN CỨU, KIỂM CHỨNG VÀ TRIỂN KHAI THUẬT TOÁN KỸ THUẬT

### 9.1. Phạm vi áp dụng và mục tiêu

Quy định thứ tự bắt buộc mà AI tuân thủ khi tự nghiên cứu các thuật toán phức tạp, đặc biệt là BEMT, khí động học, airfoil polar, tính toán stall, hình học cánh quạt, spline/NURBS và các công thức toán kỹ thuật trong PROPCON.

### 9.2. Quy trình 10 giai đoạn bắt buộc

* **Giai đoạn 1 — Xác định bài toán:** Làm rõ mục tiêu, đầu vào, đầu ra, phạm vi, ràng buộc và tiêu chí đánh giá.
* **Giai đoạn 2 — Nghiên cứu nguồn:** Ưu tiên tài liệu gốc, sách chuyên ngành, paper, tiêu chuẩn và implementation tham khảo. Ghi lại nguồn, vị trí công thức và giả thiết. Không bịa nguồn hoặc trích dẫn.
* **Giai đoạn 3 — Đặc tả toán học:** Liệt kê ký hiệu, định nghĩa biến, đơn vị, quy ước dấu, hệ tọa độ, giả thiết, miền áp dụng và điều kiện biên.
* **Giai đoạn 4 — Suy dẫn và kiểm tra:** Trình bày các bước biến đổi cần thiết; kiểm tra đại số, dấu, hệ số, số mũ, chỉ số, thứ nguyên, giới hạn và tính nhất quán với nguồn.
* **Giai đoạn 5 — Kiểm chứng độc lập:** Khi phù hợp, sử dụng Python, SymPy, NumPy/SciPy, nghiệm giải tích, dữ liệu tham chiếu hoặc implementation độc lập. Phân biệt kiểm tra code với xác minh tính đúng đắn vật lý. Không coi việc code chạy thành công là bằng chứng công thức đúng.
* **Giai đoạn 6 — Thiết kế thuật toán:** Chỉ chuyển công thức đã đủ căn cứ thành pseudocode, luồng dữ liệu và thiết kế module. Ánh xạ rõ ký hiệu toán học với biến, hàm và dữ liệu trong code.
* **Giai đoạn 7 — Lập kế hoạch kiểm thử:** Xác định test case, trường hợp biên, kết quả tham chiếu, sai số chấp nhận và tiêu chí đánh giá trước khi triển khai.
* **Giai đoạn 8 — Báo cáo chờ phê duyệt:** Trình bày nguồn, công thức, suy dẫn, giả thiết, kết quả kiểm chứng, vấn đề chưa rõ và kế hoạch triển khai; cần đưa ra hình ảnh trực quan hình học đã tạo cho người dùng duyệt nếu được yêu cầu. Trong giai đoạn nghiên cứu hoặc lập kế hoạch, chỉ đọc và phân tích; không sửa mã nguồn.
* **Giai đoạn 9 — Triển khai sau phê duyệt:** Chỉ sửa code sau khi người dùng chấp thuận phương án. Không tự ý thay đổi công thức, mô hình vật lý, thuật toán hiện có hoặc kiến trúc. Nếu phát hiện cần thay đổi những nội dung này, phải tuân thủ Mục 2 và Mục 3 của AGENTS.md.
* **Giai đoạn 10 — Kiểm thử và truy vết:** Chạy các test đã xác định, báo cáo kết quả thực tế, sai số, khác biệt so với tham chiếu, file bị sửa và các vấn đề còn tồn tại. Lưu báo cáo theo Mục 7 của AGENTS.md.

### 9.3. Các nguyên tắc bổ sung

1. Không tự sáng tạo hoặc âm thầm sửa công thức để làm cho kết quả có vẻ hợp lý.
2. Phân loại rõ từng kết quả: đã đối chiếu nguồn; đã suy dẫn; đã kiểm thử số; giả thuyết; chưa xác minh. Không tuyên bố chắc chắn vượt quá bằng chứng hiện có.
3. Nếu nguồn mâu thuẫn, giả thiết thiếu hoặc chưa đủ dữ liệu, phải nêu rõ và không tự chọn một phương án quan trọng mà không có căn cứ.
4. Giữ nguyên công thức và mô hình đã được phê duyệt. Mọi thay đổi có khả năng ảnh hưởng kết quả kỹ thuật phải được giải thích và xin phép trước.
5. Không bắt buộc sử dụng mọi công cụ ở mọi nhiệm vụ. Chọn phương pháp kiểm chứng phù hợp với loại bài toán và nêu rõ giới hạn.
6. Với hình học CAD, phân biệt rõ đường cong khép kín, mặt kín, watertight mesh và solid hợp lệ; không dùng các khái niệm này thay thế cho nhau.
7. Quy trình này bổ sung cho các quy tắc hiện có, không thay thế hoặc làm suy yếu các Mục 1–8 của AGENTS.md.

## 10. CƠ CHẾ LƯU TIẾN ĐỘ VÀ KHÔI PHỤC CÔNG VIỆC (CHECKPOINT & RECOVERY POLICY)

### 10.1. Bắt buộc duy trì file PROGRESS.md và Phân loại phạm vi áp dụng

* Mỗi dự án đang thực hiện công việc phải có file `PROGRESS.md` tại thư mục gốc của dự án.
* Nếu file đã tồn tại, Agent phải đọc và cập nhật file đó, không tạo thêm các file tiến độ trùng lặp như `PROGRESS_2.md`, `PROGRESS_NEW.md` hoặc các file tương tự.
* Nếu chưa tồn tại, Agent tạo `PROGRESS.md` trước khi bắt đầu công việc có khả năng kéo dài qua nhiều phiên.
* **Phân biệt phạm vi áp dụng theo mức độ tác vụ:**
  * **Tác vụ ngắn, cục bộ, ít rủi ro:** Với các tác vụ chỉ đọc, tra cứu thông tin, giải đáp câu hỏi, khảo sát mã nguồn hoặc chạy thử nghiệm độc lập mà không làm thay đổi cấu trúc mã nguồn, dữ liệu hay chính sách của dự án, **KHÔNG CẦN** cập nhật checkpoint rườm rà vào `PROGRESS.md` trừ khi người dùng có yêu cầu cụ thể.
  * **Tác vụ nhiều bước, kéo dài qua nhiều phiên hoặc thay đổi quan trọng:** Với các nhiệm vụ nghiên cứu thuật toán, tái cấu trúc mã nguồn, tích hợp tính năng mới, chuẩn hóa tài nguyên lớn hoặc sửa đổi chính sách hệ thống, **BẮT BUỘC** cập nhật checkpoint vào `PROGRESS.md` tại các mốc hoàn thành.
  * **Tác vụ bị gián đoạn hoặc trước khi bàn giao/kết thúc phiên:** Bắt buộc cập nhật đầy đủ trạng thái thực tế theo Mục 10.7 để bảo đảm khả năng khôi phục chính xác cho phiên tiếp theo.

### 10.2. Chủ động lưu tiến độ trước khi bị gián đoạn

* Trong phạm vi Agent có thể nhận biết, khi phát hiện một trong các tình huống sau, Agent phải ưu tiên lưu tiến độ trước khi dừng:
  * Sắp hết quota, token hoặc giới hạn sử dụng.
  * Nhận được thông báo giới hạn sử dụng hoặc lỗi quota.
  * Có nguy cơ phiên làm việc kết thúc trước khi hoàn thành nhiệm vụ.
  * Công việc bị gián đoạn bởi lỗi công cụ, lỗi môi trường hoặc lỗi thực thi.
  * Người dùng yêu cầu tạm dừng hoặc chuyển công việc sang phiên khác.
* Agent phải lưu tiến độ ngay khi nhận biết được dấu hiệu gián đoạn, không chờ đến khi hết quota hoàn toàn.
* **Giới hạn quan trọng:** Agent không được giả định rằng mình có thể biết chính xác thời điểm hết quota hoặc tiếp tục chạy sau khi phiên đã bị hệ thống dừng. Vì vậy, Agent phải cập nhật tiến độ định kỳ tại các mốc công việc quan trọng, thay vì chỉ lưu một lần ở cuối nhiệm vụ.
* Nếu Agent vẫn còn khả năng thực thi sau khi gặp lỗi quota, hãy thử lưu trạng thái. Nếu không còn khả năng thực thi, không được tuyên bố rằng tiến độ đã được lưu thành công.

### 10.3. Nội dung bắt buộc của PROGRESS.md

File `PROGRESS.md` phải phản ánh trạng thái thực tế của dự án tại thời điểm cập nhật và bao gồm các mục sau:

1. **Thông tin nhiệm vụ:**
   * Mục tiêu ban đầu của người dùng.
   * Phạm vi công việc đang thực hiện.
   * Tiêu chí hoàn thành.
2. **Trạng thái hiện tại:**
   * Các phần đã hoàn thành.
   * Phần đang thực hiện.
   * Phần chưa bắt đầu.
   * Tỷ lệ hoàn thành chỉ được ghi khi có cơ sở đánh giá; không tự ước lượng tùy tiện.
3. **Các file đã tạo hoặc chỉnh sửa:**
   * Đường dẫn tương đối từ thư mục gốc dự án.
   * Nội dung hoặc chức năng đã thay đổi.
   * Mục đích của thay đổi.
   * Trạng thái kiểm tra của từng thay đổi.
   * Các file mới tạo nhưng chưa được kiểm thử.
4. **Kết quả thực hiện:**
   * Các lệnh hoặc quy trình quan trọng đã chạy.
   * Kết quả kiểm thử, xác minh hoặc build.
   * Lỗi đã gặp, nguyên nhân đã xác định và phương án xử lý.
   * Những giả thuyết chưa được xác minh phải được ghi rõ là giả thuyết.
5. **Công việc còn dang dở:**
   * Bước đang thực hiện tại thời điểm dừng.
   * Việc chưa hoàn thành.
   * Lỗi còn tồn tại.
   * Những phần cần kiểm tra lại trước khi tiếp tục.
   * Các phụ thuộc hoặc điều kiện cần thiết để hoàn thành.
6. **Hướng dẫn tiếp tục:**
   * Bước đầu tiên Agent tiếp theo cần thực hiện.
   * Các file cần đọc trước khi sửa tiếp.
   * Lệnh chạy hoặc kiểm thử cần thiết.
   * Các ràng buộc phải giữ nguyên.
   * Các quyết định chưa được người dùng phê duyệt và không được tự ý thực hiện.
7. **Thời điểm và lý do cập nhật:**
   * Thời điểm cập nhật nếu môi trường cung cấp thông tin này.
   * Lý do lưu tiến độ: checkpoint định kỳ, hết quota, lỗi, yêu cầu tạm dừng hoặc hoàn thành nhiệm vụ.

### 10.4. Cập nhật định kỳ tại các mốc quan trọng, không cập nhật vụn vặt

* Agent chỉ cập nhật `PROGRESS.md` tại các mốc công việc thực sự quan trọng:
  * Hoàn thành một giai đoạn hoặc phân hệ tính năng.
  * Hoàn thành một thay đổi quan trọng trong mã nguồn hoặc tài liệu chính thức.
  * Sau khi sửa xong lỗi và chạy kiểm thử thành công.
  * Trước khi thực hiện thay đổi lớn có rủi ro cao hoặc trước khi chuyển sang nhóm công việc khác.
* Tuyệt đối không ghi lại các thao tác vụn vặt (như mở xem một file, chạy một lệnh tìm kiếm chuỗi). Nội dung cập nhật phải súc tích, phản ánh đúng kết quả thực tế và có giá trị khôi phục công việc.

### 10.5. Quy trình khôi phục khi bắt đầu phiên mới

Trước khi tiếp tục một nhiệm vụ đã bị gián đoạn, Agent phải:

1. Đọc `AGENTS.md` và các quy tắc liên quan.
2. Đọc `PROGRESS.md`.
3. Kiểm tra trạng thái thực tế của mã nguồn và các file liên quan.
4. Đối chiếu tiến độ được ghi với trạng thái hiện tại của dự án.
5. Xác định các thay đổi đã hoàn tất, chưa hoàn tất hoặc có thể bị gián đoạn giữa chừng.
6. Tiếp tục từ bước dang dở phù hợp nhất, không làm lại những việc đã hoàn thành và được xác minh.
7. Cập nhật `PROGRESS.md` sau khi xác nhận trạng thái thực tế.

*Lưu ý:* Không được tin tuyệt đối vào file tiến độ nếu trạng thái file thực tế cho thấy thông tin đã lỗi thời.

### 10.6. Bảo vệ mã nguồn và các thay đổi hiện có

* Không xóa hoặc ghi đè các thay đổi chưa được xác minh.
* Không tự ý hoàn nguyên các file chỉ vì không biết chúng được tạo trong phiên nào.
* Không tự ý thay đổi kiến trúc, thuật toán, công thức hoặc cấu trúc module để thuận tiện cho việc tiếp tục.
* Không đánh dấu công việc hoàn thành nếu chưa có kết quả xác minh phù hợp.
* Nếu phát hiện thay đổi chưa rõ nguồn gốc hoặc xung đột, phải kiểm tra và báo cáo trước khi can thiệp.
* Tuyệt đối không ghi API key, token, mật khẩu, thông tin xác thực hoặc dữ liệu bí mật vào `PROGRESS.md`.

### 10.7. Quy trình trước khi kết thúc phiên

Trước khi kết thúc phiên làm việc hoặc bàn giao nhiệm vụ, Agent phải:

1. Cập nhật `PROGRESS.md` với trạng thái mới nhất có thể xác minh.
2. Liệt kê các file đã tạo, sửa đổi và những thay đổi chưa được kiểm thử.
3. Ghi rõ công việc còn dang dở và bước tiếp theo.
4. Kiểm tra file tiến độ đã được ghi thành công.
5. Báo cáo ngắn gọn cho người dùng về trạng thái hiện tại và vị trí file tiến độ.

*Nếu Agent không thể hoàn tất việc lưu tiến độ, phải nêu rõ giới hạn và không tuyên bố đã lưu thành công.*

## 11. QUY CHUẨN ĐỊNH DẠNG TÀI LIỆU DOCX/PDF (DOCUMENT FORMATTING STANDARDS — DOCX/PDF)

### 11.1. Nguyên tắc kích hoạt tự động và tài liệu tham chiếu chi tiết

* **Quy tắc làm việc lâu dài:** Kể từ thời điểm ban hành, mỗi khi có yêu cầu tạo mới, chỉnh sửa, định dạng, xuất hoặc chuyển đổi tài liệu Word (`.docx`) hoặc PDF, AI phải **chủ động đọc và áp dụng nghiêm ngặt các quy chuẩn dưới đây mà không cần người dùng nhắc lại**.
* **Bắt buộc tuân thủ cho mọi báo cáo xuất ra:** Mọi báo cáo thuộc dự án (báo cáo tiến độ, kỹ thuật, nghiên cứu thuật toán, phân tích lỗi, tổng kết, hướng dẫn...) khi xuất bản định dạng PDF hoặc Word (`.docx`) **BẮT BUỘC TUÂN THỦ NGHIÊM NGẶT TOÀN BỘ QUY CHUẨN ĐỊNH DẠNG TẠI MỤC 11 NÀY**. Tuyệt đối không xuất PDF bằng các công cụ thô sơ làm hỏng công thức toán học, mất định dạng bảng biểu hoặc sai lệch phông chữ/màu sắc quy chuẩn.
* **Chuỗi công cụ (Toolchain) chuẩn hóa:** Bắt buộc sử dụng **Chuỗi Pandoc + Word COM + Humanizer** kết hợp 3 tầng xử lý nghiêm ngặt:
  1. **Tầng 1 (Văn phong & Khử dấu hiệu AI — Humanizer):** Rà soát toàn bộ bản thảo văn bản (Markdown) để loại bỏ triệt để các cấu trúc văn phong máy móc (AI writing tells: thế đối lập giả tạo Not X but Y, câu kết bài sáo rỗng một dòng, liệt kê bộ ba khiên cưỡng, lạm dụng dấu gạch ngang, từ vựng AI phóng đại/tiếp thị...). Bảo đảm lời văn tự nhiên, học thuật và chuyên nghiệp, đồng thời bảo toàn nguyên vẹn 100% dữ liệu kỹ thuật, số liệu, công thức toán học, bảng biểu và trích dẫn.
  2. **Tầng 2 (Bộ giải toán học & Khung cấu trúc — Pandoc):** Sử dụng Pandoc với cấu hình toán học chuẩn (`--from=markdown+tex_math_dollars+table_captions --to=docx --reference-doc=...`) để chuyển đổi Markdown sang Word (`.docx`), bảo đảm toàn bộ công thức toán học LaTeX được biên dịch thành cấu trúc toán học OMML bản địa (Native Word OMML Equations).
  3. **Tầng 3 (Bộ hoàn thiện định dạng & Xuất bản PDF — Microsoft Word COM Engine):** Sử dụng Microsoft Word COM Automation để hoàn thiện các quy chuẩn định dạng nâng cao: kiểm soát ngắt trang sạch sẽ (anti-blank-page, keep_with_next, widow_control), định dạng bảng biểu nền đỏ thẫm `#800000`, viền đen 0.5 pt, kiểm soát lề trang A4, cập nhật trường mã Mục lục (TOC), và kết xuất file PDF chuẩn xác 100%. Tuyệt đối không dùng các công cụ chuyển đổi trung gian làm méo mó công thức, mất định dạng bảng hoặc sai phông chữ.
* **Tài liệu đặc tả kỹ thuật chi tiết:** Toàn bộ đặc tả triển khai kỹ thuật sâu (mã XML WordprocessingML, template styles, hàm python-docx dùng chung) được lưu trữ tại:
  `PROPCON/docs/document-formatting.md`
  AI bắt buộc đối chiếu tài liệu này khi xử lý tài liệu DOCX/PDF.
* **Bộ máy điều phối và hậu xử lý dùng chung duy nhất (Master Formatter Engine):** Toàn bộ chuỗi công cụ 3 tầng nêu trên đã được đóng gói hoàn chỉnh thành module dùng chung duy nhất:
  `PROPCON/Document/common_docx_formatter.py`
  Mọi Agent, phiên làm việc (chat session) và tác vụ xuất bản DOCX/PDF trong toàn dự án **BẮT BUỘC sử dụng module này**, nghiêm cấm việc tự viết lại logic hậu xử lý DOCX/PDF thủ công, chắp vá (xem chi tiết quy chuẩn sử dụng tại Mục 11.11).

### 11.2. Chuẩn hóa thông tin Tác giả, Đơn vị, Địa điểm và Thời gian (Document Ownership & Metadata Standards)

* **TUYỆT ĐỐI KHÔNG ĐƯỢC ĐỀ CẬP CÔNG TY / TẬP ĐOÀN (Hình 1):**
  * **Nghiêm cấm tuyệt đối** việc ghi tên hoặc đề cập bất kỳ công ty, tập đoàn, doanh nghiệp, cơ quan hay pháp nhân nào (chẳng hạn: *Tập đoàn Công nghiệp - Viễn thông Quân đội (Viettel)*, *Tổng công ty Công nghiệp Công nghệ cao Viettel (VHT)*, *Trung tâm Công nghệ Hàng không Vũ trụ (VATC)*, hoặc bất kỳ cơ quan/doanh nghiệp nào khác như lỗi hiển thị trong *Hình 1*) trên trang bìa (Cover Page), tiêu đề tài liệu, header, footer hoặc phần kiểm soát tài liệu.
  * **Tuyệt đối cấm đề cập đường dẫn lưu trữ chứa tên cơ quan / doanh nghiệp (Hình 1):** Nghiêm cấm ghi bất kỳ đường dẫn thư mục, kho lưu trữ hoặc ổ đĩa nào chứa tên cơ quan, doanh nghiệp (chẳng hạn `G:\My Drive\VATC\Code`, `VATC/Code...` hoặc bất kỳ đường dẫn nào có chứa `VATC`, `Viettel`, `VHT`...) trong tiêu đề chương mục, nội dung đoạn văn, tên bảng biểu (`Caption`), tên hình vẽ hay phần phụ lục (như lỗi hiển thị trong *Hình 1: Bảng 1.1... tại G:\My Drive\VATC\Code*). Bắt buộc thay thế bằng các thuật ngữ kỹ thuật trung tính: `kho lưu trữ mã nguồn lịch sử`, `thư mục lưu trữ lịch sử` hoặc `kho lưu trữ phiên bản cũ`.
  * **Phạm vi áp dụng và Bảo tồn trích dẫn học thuật / tiêu chuẩn kỹ thuật:**
    * *Vị trí cấm tuyệt đối:* Trang bìa (Cover Page), tiêu đề báo cáo, header, footer, bảng thông tin kiểm soát tài liệu, và toàn bộ các đường dẫn thư mục/ổ đĩa nội bộ trong toàn văn bản. Dự án PROPCON là công trình kỹ thuật độc lập; mọi danh xưng cơ quan/doanh nghiệp không được xuất hiện tại các vị trí này.
    * *Trường hợp bảo tồn tính toàn vẹn khoa học:* Quy định này **TUYỆT ĐỐI KHÔNG ÁP DỤNG** để xóa nguồn trích dẫn học thuật, tên các tác giả công trình nghiên cứu, tên các tổ chức khoa học, viện nghiên cứu quốc tế hoặc cơ quan ban hành tiêu chuẩn kỹ thuật hàng hải / hàng không (chẳng hạn: NASA, MIT, ITTC, IMO, ISO, AIAA, Carlton, ABS, DNV...) trong danh mục Tài liệu tham khảo (References / Bibliography), trong các công thức toán học và nội dung phân tích lý thuyết chuyên ngành. Các thông tin này phải được bảo toàn nguyên vẹn nhằm bảo đảm tính liêm chính học thuật và khả năng truy vết thực nghiệm.
* **Chuẩn hóa thông tin Tác giả và Chuyên ngành duy nhất:**
  * **Họ và tên Tác giả:** **Trần Hiếu Nghĩa**
  * **Chuyên ngành:** **Song ngành Kĩ thuật tàu thuỷ - Kĩ thuật hàng không**
  * **Quy tắc thay thế:** Thay thế toàn bộ các cụm từ chung chung (như *"Nhóm tác giả & Biên soạn"*, *"Nhóm Kỹ sư Nghiên cứu Khí động học & Công nghệ CAD/CFD PROPCON"*) bằng chính xác họ tên và chuyên ngành của Tác giả:
    * `Tác giả: Trần Hiếu Nghĩa`
    * `Chuyên ngành: Song ngành Kĩ thuật tàu thuỷ - Kĩ thuật hàng không`
* **Quy chuẩn Địa điểm và Thời gian phát hành tài liệu:**
  * **Địa điểm:** Cố định là **TP. Hồ Chí Minh** (hoặc TP.Hồ Chí Minh).
  * **Thời gian:** AI **tự động lấy và điền theo thời gian thực tế của hệ thống** tại thời điểm xuất/tạo báo cáo (định dạng chuẩn: `TP. Hồ Chí Minh, tháng MM năm YYYY` hoặc `TP. Hồ Chí Minh, ngày DD tháng MM năm YYYY`).
  * **Khối thông tin định danh / Metadata trên trang bìa & bảng kiểm soát**, bắt buộc thiết lập **căn lề trái (Left-aligned)**
* **TUYỆT ĐỐI KHÔNG ĐỀ CẬP DỮ LIỆU, CÔNG CỤ HOẶC CƠ SỞ DỮ LIỆU CỦA AI / QUẢN TRỊ NỘI BỘ:**
  * **Nghiêm cấm tuyệt đối** việc đưa vào nội dung báo cáo kỹ thuật, đồ án, bài báo khoa học bất kỳ thông tin nào thuộc về hạ tầng vận hành AI, cơ sở dữ liệu bộ nhớ của AI hoặc quản trị phiên nội bộ (chẳng hạn: `Spec-Kit`, `SESSION_REGISTRY.md`, `ai-memory`, `AGENTS.md`, `GEMINI.md`, `PROGRESS.md`, `HANDOFF.md`, `TASK_STATE.md`, `Conversation ID`, trạng thái đóng băng lưu trữ cá nhân `FROZEN`/`ARCHIVE`, ngày chốt đóng băng thư mục nội bộ, đường dẫn ổ đĩa cá nhân `g:\My Drive\...`, tên skill `/checkformat`, `/hallucheck`, `/manageproject`...).
  * Báo cáo kỹ thuật và đồ án chuyên ngành chỉ trình bày **nội dung khoa học, thuật toán, kiến trúc phần mềm chuyên môn, quy trình kỹ thuật và kết quả kiểm chứng thực nghiệm/mô phỏng**.

### 11.3. Phông chữ và kiểu trình bày văn bản

* **Phông chữ thống nhất:** Sử dụng **Times New Roman** trong toàn bộ tài liệu (trừ trường hợp nhúng code hoặc công thức chuyên dụng có yêu cầu riêng).
* **Bảng phân cấp cỡ chữ, kiểu dáng và màu sắc:**

| Thành phần | Cỡ chữ | Kiểu dáng | Căn chỉnh lề | Màu chữ | Khoảng cách & Quy tắc |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Tiêu đề chính** | **13.5 pt** | In đậm, **IN HOA** | Căn giữa | **Đen (`#000000`)** | Không thụt đầu dòng, `keep_with_next = True` |
| **Tiêu đề phụ** | **13.0 pt** | In đậm, **IN HOA** | Căn giữa | **Đen (`#000000`)** | Không thụt đầu dòng, `keep_with_next = True` |
| **Đầu mục đánh số (1., 2., 3., 4.)** | **12.5 pt** | In đậm | Căn trái | **Đen (`#000000`)** | Không thụt đầu dòng, `keep_with_next = True` |
| **Mục reference nhỏ cấp 1 (1.1, 1.2...)** | **12.0 pt** | In đậm | Căn trái | **Đen (`#000000`)** | Không thụt đầu dòng, `keep_with_next = True` |
| **Mục reference nhỏ cấp 2 (1.2.1, 1.2.2...)** | **12.0 pt** | In đậm nghiêng | Căn trái | **Đen (`#000000`)** | **Luôn màu đen**, cấm màu xanh mặc định |
| **Mục reference nhỏ cấp 3 (1.2.1.1...)** | **12.0 pt** | In nghiêng | Căn trái | **Đen (`#000000`)** | **Luôn màu đen**, cấm màu xanh mặc định |
| **Nội dung văn bản thông thường (Body)** | **12.0 pt** | Chữ thường | **Justify** (Căn đều) | **Đen (`#000000`)** | **Thụt đầu dòng 1.0 cm**, giãn dòng **1.2 lines** |
| **Thuyết minh mô tả code / Ghi chú** | **10.0–12.0 pt** | Chữ thường / Nghiêng | Justify / Căn trái | **Đen (`#000000`)** | **Bắt buộc chữ màu đen**, cấm màu xanh lơ/xám |
| **Khối trích dẫn mã nguồn (Code Block)** | **9.5 pt** | Courier New / Consolas | **Căn lề trái** | **Trắng (`#FFFFFF`)** | **Nền đen (`#000000` hoặc `#1E1E1E`)**, căn trái, giãn dòng đơn 1.0 (Ngoại lệ 2) |
| **Chữ trong ô bảng biểu (dữ liệu)** | **9.5 pt** | Chữ thường | Căn giữa dọc | **Đen (`#000000`)** | Giãn dòng đơn, không thụt đầu dòng |
| **Chữ trong ô tiêu đề bảng biểu** | **9.5 pt** | In đậm | Căn giữa dọc & ngang | **Trắng (`#FFFFFF`)** | Nền đỏ thẫm `#800000` (Ngoại lệ 1) |
| **Khối thông tin định danh / Metadata (Mã tài liệu, Tác giả...)** | **11.5–12.0 pt** | Chữ thường, nhãn in đậm | **Căn lề trái (Left)** | **Đen (`#000000`)** | **Luôn căn trái**, tuyệt đối cấm căn đều Justify, không thụt đầu dòng |
| **Tên bảng / Tên hình (Caption)** | **11.0 pt** | **In đậm & In nghiêng** | Căn giữa | **Đen (`#000000`)** | Đặt **NGAY DƯỚI** đối tượng; chỉ áp dụng cho dòng khớp đúng số hiệu `Hình X.Y:` / `Bảng X.Y:`, tuyệt đối không định dạng nhầm đoạn văn nội dung bắt đầu bằng chữ "Hình ..." hoặc "Bảng ..." thành in đậm/nghiêng/căn giữa |
| **Số trang** | **11.0 pt** | Chữ thường | Căn giữa ở Footer | **Đen (`#000000`)** | Đặt tại chân trang |

* **Quy tắc định dạng đoạn văn:**
  * **Quy định tuyệt đối về màu chữ (Pure Black Policy — #000000):**
    * **100% màu đen cho toàn bộ đề mục, body text và thuyết minh code:** Tất cả toàn bộ chữ của mọi cấp đề mục (từ tiêu đề chính, tiêu đề phụ, đầu mục lớn 1., 2. đến các mục reference nhỏ như `1.2.1` hoặc `1.2.1.1`...), toàn bộ nội dung body text, đoạn văn, danh sách gạch đầu dòng (`-`), caption hình/bảng, và **đặc biệt là toàn bộ các trích đoạn thuyết minh mô tả, diễn giải hoặc chú thích cho code** **BẮT BUỘC LUÔN ĐỂ MÀU ĐEN (`#000000` / RGB: `0, 0, 0`)**. Nghiêm cấm dùng màu xanh lơ (cyan/light blue), màu xanh nhạt hoặc xám mờ cho phần thuyết minh/ghi chú code.
    * **Tuyệt đối cấm màu xanh mặc định (Blue Accent) của Word/Pandoc:** Nghiêm cấm để Microsoft Word hoặc Pandoc tự động áp dụng màu xanh lam mặc định (`#1F4E79`, `#2E74B5`, `#4472C4`, hoặc bất kỳ sắc thái xanh/xám nào) cho các mục reference nhỏ (`1.2.1`, `1.2.1.1`, Heading 3, Heading 4, Heading 5) hay liên kết cross-reference. Mọi style heading trong file Word hoặc Pandoc reference-doc phải được cấu hình rõ ràng `w:color w:val="000000"`.
    * **Hai trường hợp ngoại lệ duy nhất về màu chữ trắng (`#FFFFFF`):**
      1. Chữ màu trắng (`#FFFFFF`) in đậm trên nền đỏ thẫm `#800000` tại hàng tiêu đề của bảng biểu.
      2. Chữ màu trắng (`#FFFFFF`) trên **nền đen (`#000000` hoặc `#1E1E1E`)** trong các khối trích dẫn mã nguồn (Code Block). Ngoài hai trường hợp này, không có bất kỳ ngoại lệ màu chữ nào khác trong toàn bộ tài liệu.
  * **Định dạng canh chữ (Text Alignment):** Bắt buộc canh chữ toàn bộ nội dung văn bản báo cáo là **Justify** (căn đều hai bên). Mọi đoạn văn thông thường (`Normal`, body text) phải được thiết lập thuộc tính căn chỉnh `Justify` (`w:jc w:val="both"`), tuyệt đối không để căn trái (Left-aligned) tự do làm mất tính thẩm mỹ và tính trang trọng của báo cáo kỹ thuật. Riêng đối với Khối trích dẫn mã nguồn (Code Block) và **Khối thông tin định danh / Metadata trên trang bìa & bảng kiểm soát**, bắt buộc thiết lập **căn lề trái (Left-aligned)**.
  * **Quy chuẩn canh lề khối thông tin định danh / Metadata (Metadata Left-Alignment Policy):**
    * Toàn bộ khối thông tin định danh, metadata trên trang bìa và bảng kiểm soát (như: `Mã tài liệu:`, `Phiên bản phát hành:`, `Tác giả:`, `Chuyên ngành:`, `Địa điểm & Thời gian:`, `Người thực hiện:`, `Mã định danh:`, `Ngày hoàn thành:`...) **BẮT BUỘC LUÔN CĂN LỀ TRÁI (`Left-aligned` / `WD_ALIGN_PARAGRAPH.LEFT` / `<w:jc w:val="left"/>`)**.
    * **TUYỆT ĐỐI NGHIÊM CẤM ÁP DỤNG CĂN ĐỀU (JUSTIFY)** cho khối thông tin này. *(Nguyên nhân lỗi thực tế: Khi một đoạn metadata có các dòng ngắn hoặc ngắt dòng mềm `<w:br/>` mà bị áp dụng Justify, Microsoft Word sẽ kéo giãn khoảng cách trắng giữa các từ ra toàn bộ chiều rộng trang để lấp đầy biên lề, tạo ra các khoảng trống dị dạng rất xấu như `Mã               tài               liệu:               ...`)*.
    * **Thụt lề và khoảng cách:** Tuyệt đối không thụt đầu dòng (`first_line_indent = Inches(0)` / `0 cm`), không thụt lề trái, khoảng cách dòng `1.15 lines`, `Space Before: 2 pt`, `Space After: 2 pt`.
    * **Tách đoạn độc lập:** Mỗi trường thông tin metadata phải là một paragraph riêng biệt hoặc được tách đoạn rõ ràng trong mã nguồn Markdown / Python, tránh dùng soft line breaks (`\n` / `<w:br/>`) dồn cục.
  * Bắt buộc sử dụng Word Styles thực sự (`Heading 1`, `Heading 2`, `Heading 3`, `Heading 4`, `Normal`, `Caption`, `Table`) thay vì bôi đen định dạng thủ công từng đoạn.
  * Giữ nhất quán khoảng cách trước/sau đoạn (`Space Before: 0 pt`, `Space After: 3–4 pt`).
  * Tuyệt đối không tự động áp dụng thụt đầu dòng cho tiêu đề, đầu mục, chú thích bảng, chú thích hình, công thức hoặc thành phần đặc biệt.
  * Nghiêm cấm dùng nhiều dấu cách (space), phím Tab liên tiếp hoặc các dòng Enter trống để căn chỉnh bố cục.
  * Bắt buộc bật thuộc tính giữ tiêu đề đi cùng nội dung bên dưới (`keep_with_next`), tránh tiêu đề bị cô lập ở cuối trang.
  * **Tuyệt đối không đề cập số byte và số dòng của tệp trong đoạn văn (Hình 2):**
    * Nghiêm cấm ghi thông tin kỹ thuật vụn vặt về dung lượng byte hoặc số dòng mã nguồn thô của từng tệp (ví dụ: `(4,256 bytes, 77 dòng)`, `(8,508 bytes, 183 dòng)`, `(194,587 bytes)` như lỗi trong *Hình 2*) vào các đoạn văn mô tả trong thân bài báo cáo.
    * Văn phong báo cáo kỹ thuật học thuật phải tập trung vào: Tên module/tệp, vai trò chức năng, nguyên lý toán học, thuật toán và giải pháp kỹ thuật.
  * **Ghi nhận và siết chặt quy tắc cách dòng & tạo bullet gạch đầu dòng (`-`) sau dấu hai chấm (Hình 3):**
    * **Ghi nhận ca lỗi thực tế từ Hình 3:** Nghiêm cấm tuyệt đối trường hợp sau câu giới thiệu kết thúc bằng dấu hai chấm (`:`) lại viết dồn cục trên cùng một đoạn văn hoặc dùng số thứ tự nội dòng `1. ... 2. ... 3. ...` (gây lỗi văn bản dính khối, mất thẩm mỹ và khó theo dõi như trong *Hình 3*).
    * **Quy chuẩn bắt buộc:** Khi câu văn kết thúc bằng dấu hai chấm (`:`) để giới thiệu một danh mục liệt kê:
      1. **BẮT BUỘC chèn một dòng trống (blank line)** ngay sau câu giới thiệu.
      2. **BẮT BUỘC xuống dòng và sử dụng ký hiệu bullet gạch đầu dòng (`-`)** cho từng mục liệt kê độc lập. Tuyệt đối không đánh số thứ tự `1., 2., 3.` trừ khi quy trình đó có tính thứ bậc thời gian nghiêm ngặt.
      3. Mỗi mục bullet phải được thụt lề 1.0 cm (`w:ind w:left="567" w:hanging="284"`), giãn dòng 1.2 lines, có khoảng cách đoạn gọn gàng (`Space Before: 0 pt`, `Space After: 2–3 pt`).
    * **Phân cấp danh sách đa tầng (Multi-level Bullet Lists — Hình 1):** Khi có từ 2 lần liệt kê phân cấp trở lên (mục nhỏ của mục vừa của mục lớn):
      * **Mục cấp 1 (Mục vừa):** Bắt buộc sử dụng ký hiệu gạch đầu dòng (`-`), thụt lề 1.0 cm (`w:ind w:left="567" w:hanging="284"`), giãn dòng 1.2 lines, `Space After: 2–3 pt`.
      * **Mục cấp 2 (Mục nhỏ của mục vừa):** BẮT BUỘC áp dụng ký hiệu dấu cộng (`+`) *(như ví dụ trực quan trong Hình 1)*, thụt lề sâu hơn: 1.5 cm (`w:ind w:left="850" w:hanging="284"`), giãn dòng 1.2 lines, `Space After: 2–3 pt`.
      * **Mô hình định dạng chuẩn:**
        ```text
        Câu giới thiệu mục lớn :

            -   Mục vừa (cấp 1) :

                +   Mục nhỏ (cấp 2)
                +   Mục nhỏ tiếp theo (cấp 2)
        ```
    * **Quy chuẩn danh sách đánh số thứ tự theo bước (Numbered Lists):**
      * **Nguyên tắc phân đoạn độc lập:** Khi trình bày các quy trình, thuật toán, pipeline xử lý hoặc các bước có tính thứ bậc thời gian nghiêm ngặt (ví dụ: `1. `, `2. `, `3. `... như pipeline Mục 2.1):
        1. **Mỗi bước bắt buộc là một paragraph độc lập:** Tuyệt đối không được viết dồn cục liên tiếp các số thứ tự `1. ... 2. ... 3. ...` trong cùng một đoạn văn.
        2. **Cách dòng trong Markdown nguồn:** Bắt buộc chèn một dòng trống (blank line) sau câu dẫn kết thúc bằng dấu hai chấm (`:`), và giữa từng bước `1.`, `2.`, `3.`... bắt buộc có dòng trống phân cách để Pandoc phân tích thành các khối đoạn văn riêng biệt.
        3. **Định dạng thụt lề và khoảng cách trong Word/DOCX:**
           * Căn chỉnh lề: **Căn đều hai bên (Justify)**.
           * Thụt lề trái (Left Indent): **1.0 cm** (`w:ind w:left="567"`).
           * Nhô đầu dòng / Treo (Hanging Indent): **-0.5 cm** (`w:ind w:hanging="283"`). Con số `1.`, `2.` nhô ra phía trước, toàn bộ phần thân văn bản thụt lề thẳng hàng tại mốc 1.0 cm.
           * Giãn dòng: **1.2 lines**.
           * Khoảng cách đoạn: `Space Before: 2 pt`, `Space After: 3 pt`.
           * Phông chữ: **Times New Roman 12.0 pt**, **màu đen `#000000`**.
           * Cơ chế nhận diện: Script xử lý DOCX bắt buộc nhận diện cả cú pháp đánh số thủ công `re.match(r'^\d+\.\s', text)` lẫn thuộc tính Word native numbering XML (`p._p.xpath('./w:pPr/w:numPr')`), tránh nhầm lẫn với `Heading 1` hay `Normal Body Text`.
      * **Phân cấp mục con của danh sách đánh số (Sub-items):** Khi một bước đánh số có các tùy chọn hoặc mục con cấp 2 (ví dụ: các cờ cấu hình dưới bước 9):
        * Bắt buộc sử dụng ký hiệu dấu cộng (`+`), cách dòng trống trước mục con đầu tiên.
        * Thụt lề trái (Left Indent): **1.5 cm** (`w:ind w:left="850"`).
        * Nhô đầu dòng / Treo: **-0.5 cm** (`w:ind w:hanging="283"`).
        * Giãn dòng 1.2 lines, `Space Before: 1 pt`, `Space After: 2 pt`, Times New Roman 12.0 pt, màu đen `#000000`.
    * **Phạm vi áp dụng và Ngoại lệ nghiêm cấm Bullet:**
      * Quy chuẩn bullet danh sách trên chỉ áp dụng cho nội dung văn bản thông thường (body text).
      * **TUYỆT ĐỐI KHÔNG ÁP DỤNG BULLET CHO:**
        1. **MỤC LỤC TỔNG THỂ (TOC)**, **DANH MỤC HÌNH VẼ (LOF)**, **DANH MỤC BẢNG BIỂU (LOT)**, và **DANH MỤC TỪ VIẾT TẮT / THUẬT NGỮ (Glossary)**: Tuyệt đối không dùng bullet (dấu chấm tròn `•`, gạch đầu dòng `-`, ô vuông...) như Hình 5, mà phải trình bày theo chuẩn Mục lục học thuật Dot Leader có dấu chấm dẫn dòng `. . . .` kéo dài tới số trang căn thẳng hàng sát lề phải (xem Mục 11.7.2).
        2. **Khối trích dẫn mã nguồn (Code Blocks)**.
        3. **Công thức toán học độc lập (Math Equations)**.
        4. **Các ô trong bảng biểu (Data Tables)** (trừ trường hợp một ô văn bản chứa danh sách điều kiện cần liệt kê phân đoạn rõ ràng).
  * Nếu người dùng có quy định riêng cho một tài liệu cụ thể, ưu tiên quy định cụ thể đó.

### 11.4. Màu sắc và định dạng bảng biểu

* **11.4.1. Hàng tiêu đề bảng (Table Header):**
  * Áp dụng màu đỏ bã trầu / đỏ thẫm theo thông số:
    * **Mã HEX:** `#800000`
    * **Mã RGB:** `128, 0, 0`
  * **Màu nền hàng tiêu đề:** Đỏ thẫm `#800000` toàn bộ ô tiêu đề.
  * **Màu chữ:** Màu trắng (`#FFFFFF`), in đậm, phông Times New Roman 9.5–10 pt.
  * **Quy chuẩn màu sắc công thức toán học trong Header (Header OMML Math Standard):**
    * 100% công thức toán học Word Equation / OMML (`<m:oMath>`) nằm trong hàng tiêu đề bảng biểu (Table Header Row - nền đỏ thẫm `#800000`) **BẮT BUỘC PHẢI MANG MÀU TRẮNG (`#FFFFFF`) VÀ IN ĐẬM (BOLD)**, cỡ chữ 9.5 pt (`w:sz="19"`).
    * **Tuyệt đối cấm lỗi công thức màu đen (`#000000`) trên nền đỏ thẫm `#800000`:** `python-docx` khi duyệt qua `p.runs` sẽ bỏ qua các run toán học `<m:r>` và các thuộc tính điều khiển `<m:ctrlPr>` của OMML, khiến Word hiển thị màu đen mặc định gây mất tương phản nghiêm trọng trên nền đỏ thẫm. Mã nguồn hậu xử lý (`Document/common_docx_formatter.py`) bắt buộc phải gọi hàm `colorize_math_in_table_cell(cell, hex_color="FFFFFF", bold=True, sz_half_pt=19)` để áp dụng trực tiếp `<w:rPr><w:b/><w:color w:val="FFFFFF"/><w:sz w:val="19"/></w:rPr>` vào tất cả `<m:r>`, dấu ngoặc `<m:d>`, và các toán tử điều khiển `<m:ctrlPr>` (phân số, căn thức, chỉ số).
  * **Căn chỉnh:** Căn giữa theo cả chiều ngang và chiều dọc.
  * **Tuyệt đối cấm:** Không tự ý thay màu đỏ thẫm bằng màu xanh dương, xanh lá, xám hoặc bất kỳ màu nào khác.
* **11.4.2. Đường viền và bố cục bảng:**
  * Đường viền dạng lưới đơn, màu đen (`#000000`), độ dày mục tiêu **0.5 pt** (`w:sz="4"`).
  * Bảng phải được căn giữa trang giấy và nằm gọn trong vùng lề cho phép; không để bảng tràn lề hoặc cắt nội dung.
  * Giữ độ rộng cột phù hợp với nội dung; không thu nhỏ chữ đến mức khó đọc.
  * Chữ trong ô bảng mặc định **9.5 pt Times New Roman**, căn giữa theo chiều dọc. Căn ngang theo loại dữ liệu (văn bản căn trái, số liệu căn giữa/phải).
  * Bắt buộc bật lặp lại hàng tiêu đề khi bảng kéo dài qua nhiều trang (`w:tblHeader`).
* **11.4.3. Tên bảng (Table Caption):**
  * Tên bảng đặt **NGAY BÊN DƯỚI BẢNG** (quy ước riêng bắt buộc của mẫu đã xác lập). Tuyệt đối không tự ý đổi thành đặt phía trên.
  * Định dạng: Times New Roman, **in nghiêng và in đậm**.
  * Cấu trúc: `Bảng X. Tên bảng...`
  * Đánh số bảng nhất quán, liên tục, không trùng số và không để sót số thứ tự.
* **11.4.4. Tạo kiểu bảng dùng chung:**
  * Mọi bảng mới phải kế thừa cùng bộ định dạng dùng chung về màu sắc `#800000`, đường viền đen 0.5 pt, font 9.5 pt và caption bên dưới.
  * Trong mã nguồn tạo DOCX (python-docx), gom logic định dạng bảng vào hàm/module dùng chung, không định dạng từng bảng theo cảm tính.

### 11.5. Hình ảnh và chú thích hình

* Hình ảnh được căn giữa theo chiều ngang trang giấy.
* Giữ nguyên tỷ lệ gốc của hình, không kéo méo, nén dẹt hoặc kéo giãn.
* Kích thước hình phải cân đối, rõ nét, nằm trong giới hạn lề trang.
* Chú thích đặt **NGAY DƯỚI HÌNH**, định dạng Times New Roman, **in nghiêng và in đậm**, cấu trúc: `Hình X. Tên hình`.
* Đối với mô hình CAD 3D chân vịt, hình phải thể hiện rõ hình học cánh, moay-ơ và trạng thái solid/sewing. Nghiêm cấm tạo hình giả lập hoặc dùng hình không tương thích với kết quả thực tế.
* Đánh số hình nhất quán và giữ chú thích đi liền với hình.

### 11.6. Công thức toán học và Khối trích dẫn mã nguồn (Code Blocks)

* **11.6.1. Công thức toán học (Pandoc OMML Equation Standard):**
  * **Cấm tuyệt đối công thức giả mã (Zero Pseudo-code Equations):**
    * Tuyệt đối không biểu diễn công thức toán bằng chuỗi ký tự thô / giả mã lập trình như `K_T = T / (rho * n^2 * D^4)` với các ký tự toán học máy tính (`/`, `*`, `^`) hoặc viết tên chữ Hy Lạp dạng chữ Latinh thô (`rho`, `eta`, `omega`) trong bất kỳ văn bản báo cáo hoặc tài liệu mẫu nào.
    * Mọi công thức đều phải là đối tượng toán học Word Equation (OMML) thực sự, không được dùng văn bản thuần (plain text) để giả lập công thức.
  * **Bắt buộc cú pháp toán LaTeX chuẩn trong tệp nguồn Markdown:**
    * Mọi công thức độc lập (display math) bắt buộc đặt trong khối `$$...$$`, nằm trên dòng riêng biệt và có dòng trống phân cách ở cả phía trên lẫn phía dưới. Số thứ tự công thức đặt sát lề phải bằng lệnh `\qquad (1)`, `\qquad (2)`.
      ```latex
      $$
      K_T = \frac{T}{\rho \cdot n^2 \cdot D^4} \qquad (1)
      $$
      ```
    * Mọi ký hiệu toán học, biến số nội dòng (inline math) trong các đoạn văn bản mô tả hoặc trong các ô bảng biểu bắt buộc phải bao bọc trong cặp dấu `$`, ví dụ: `$K_T$`, `$T$`, `$\rho$`, `$n$`, `$D$`, `$\mathrm{kg/m^3}$`, `$\eta_0$`.
  * **Cơ chế chuyển đổi bản địa OMML qua Pandoc:**
    * Bắt buộc biên dịch Markdown sang DOCX bằng Pandoc với cờ `--from=markdown+tex_math_dollars+table_captions --to=docx` để chuyển đổi 100% công thức toán LaTeX thành định dạng Word Equation bản địa (thẻ OMML `<m:oMath>`, `<m:oMathPara>`).
    * Giữ khả năng tương thích chỉnh sửa trực tiếp trong Microsoft Word và MathType. Tuyệt đối không thay công thức bằng ảnh chụp hoặc văn bản thuần.
    * Bảo toàn nguyên vẹn biến số, ký hiệu Hy Lạp, chỉ số trên/dưới, số mũ, dấu toán học và đơn vị.
    * Phần giải thích biến đặt ngay sau công thức, bắt đầu tự nhiên (ví dụ: `trong đó $D$ là...`).
    * Bắt buộc kiểm tra công thức trong cả DOCX (kiểm tra XML thẻ `<m:oMath>`) và PDF sau khi xuất, phát hiện và sửa kịp thời lỗi font, vỡ ký hiệu hoặc công thức bị cắt xén.
    * **Đồng bộ màu sắc công thức theo ngữ cảnh hiển thị:**
      * Công thức trong nội dung văn bản chính và các ô dữ liệu bảng biểu: màu đen chuẩn (`#000000`).
      * Công thức nằm trong Header bảng biểu (nền đỏ thẫm `#800000`): **BẮT BUỘC màu trắng (`#FFFFFF`) và in đậm**, bảo đảm độ tương phản tối đa và tính thẩm mỹ xuất bản học thuật.
* **11.6.2. Định dạng trích dẫn mã nguồn (Code Snippets & Code Blocks):**
  * **Quy chuẩn khối code (Code Block):** Khi trích dẫn mã nguồn, **BẮT BUỘC hiển thị chuẩn giao diện tối: màu chữ TRẮNG (`#FFFFFF`) trên nền màu ĐEN (`#000000` hoặc `#1E1E1E` dark terminal style)**.
    * **Phông chữ:** Monospace chuẩn (**Consolas** hoặc **Courier New**), cỡ chữ **9.5 pt**.
    * **Căn chỉnh lề:** **Căn lề trái (Left-aligned)**, không căn đều Justify, không thụt đầu dòng kiểu văn bản để bảo toàn thụt đầu dòng cấu trúc code.
    * **Giãn dòng:** **Giãn dòng đơn (1.0 line)**, khoảng cách dòng gọn gàng, có padding lề trái 0.5 cm.
    * **Màu nền khối:** Đen tuyền (`#000000`) hoặc xám đen đậm (`#1E1E1E`), tuyệt đối không để nền trắng chữ đen hoặc nền trắng chữ xanh.
  * **Quy chuẩn thuyết minh mô tả cho code (Code Explanations & Notes):**
    * Toàn bộ phần chữ thuyết minh, diễn giải thuật toán trước/sau khối code, tiêu đề mô tả trích đoạn (ví dụ: *# Trích đoạn cấu trúc main.py: lines 1-78*) hoặc các chú thích phân tích logic code **BẮT BUỘC SỬ DỤNG MÀU CHỮ ĐEN (`#000000`)**.
    * **Tuyệt đối cấm** sử dụng màu xanh lơ (cyan/light blue), màu xanh dương nhạt hoặc xám mờ cho chữ thuyết minh mô tả code. Cỡ chữ thuyết minh: 11.0–12.0 pt (nếu là đoạn văn bên ngoài) hoặc 9.5 pt (nếu là chú giải phụ).

### 11.7. Bố cục trang, phân trang và định dạng Mục lục / Danh mục tra cứu

#### 11.7.1. Quy tắc ngắt trang giữa các phần lớn (Major Document Sections Page Break Policy)

* **Phân biệt rõ 4 cơ chế ngắt trang trong tài liệu:**
  1. **Lệnh ngắt trang cứng (Hard Page Break):** Chèn ngắt trang vật lý trực tiếp trong văn bản (`Page Break`, `\newpage`, `<w:br w:type="page"/>`).
  2. **Thuộc tính ngắt trang trước đoạn (Paragraph Format Property):** Thuộc tính `page_break_before = True` (mã XML `<w:pageBreakBefore/>`) gắn vào style của Heading trong Word hoặc Pandoc reference-doc.
  3. **Thuộc tính neo giữ dòng và đoạn văn:** Thuộc tính `keep_with_next = True` (giữ tiêu đề liền với đoạn văn sau) và `widow_control = True` (chống dòng mồ côi cô lập ở đầu/cuối trang).
  4. **Ngắt trang tự nhiên (Natural Page Flow):** Luồng trang tự động tràn sang trang mới khi nội dung vượt quá chiều cao vùng in cho phép của trang A4.

* **Nguyên tắc chống tạo trang trắng thừa (Anti-Blank-Page Rule):**
  * **TUYỆT ĐỐI KHÔNG KẾT HỢP HAI CƠ CHẾ ĐỒNG THỜI:** Tuyệt đối không chèn lệnh ngắt trang cứng (`\newpage` hoặc `<w:br w:type="page"/>`) ngay trước một heading đã có sẵn thuộc tính `page_break_before = True`. Sự kết hợp chồng lặp này sẽ ép Word sinh ra một trang giấy trắng trống trơn ở giữa hai mục.
  * **Mỗi ranh giới chuyển mục chỉ dùng DUY NHẤT một cơ chế ngắt trang:** Hoặc dựa vào thuộc tính `page_break_before = True` của style Heading, hoặc dùng hard page break thủ công trước heading không có thuộc tính đó.
  * **Tuyệt đối không chèn hai lệnh Page Break liên tiếp nhau.**
  * Bắt buộc bật thuộc tính chống dòng mồ côi (`widow_control = True`, `keep_with_next = True`) cho mọi tiêu đề, kiểm soát chặt chẽ để không có tiêu đề nằm cô lập ở đáy trang hoặc dòng văn bản lẻ loi trôi sang trang sau.

* **Danh sách các Major Document Sections bắt buộc bắt đầu ở đầu trang mới:**
  1. Trang bìa / Tiêu đề (Cover Page / Title Page).
  2. Thông tin phiên bản & Kiểm soát tài liệu (Document Control / Revision History).
  3. Tóm tắt kỹ thuật / Lời nói đầu (Executive Summary / Abstract) *(như Hình 3)*.
  4. Mục lục tổng thể (Table of Contents) *(như Hình 2)*.
  5. Danh mục hình vẽ (List of Figures) *(như Hình 4)*.
  6. Danh mục bảng biểu (List of Tables).
  7. Danh mục từ viết tắt, ký hiệu & Thuật ngữ (List of Abbreviations / Nomenclature / Glossary).
  8. Mỗi Phần lớn mới (Part I, Part II...) hoặc Chương lớn mới (Chapter 1, Chapter 2...).
  9. Kết luận kỹ thuật & Kiến nghị (Conclusions & Recommendations).
  10. Tài liệu tham khảo (References / Bibliography).
  11. Các Phụ lục kỹ thuật chuyên sâu (Technical Appendices).

* **CÁC NGOẠI LỆ BẮT BUỘC KHÔNG CHÈN PAGE BREAK:**
  * **NGOẠI LỆ 1 — Major Section nằm ở trong Mục lục và các Danh mục tra cứu:**
    * Khi các đề mục Phần lớn, Chương lớn (như *Phần 1, Phần 2, Chương 1, Chương 2, Kết luận, Phụ lục...*) xuất hiện dưới dạng các dòng mục tra cứu, dòng dẫn xuất hoặc phân nhóm tra cứu **bên trong MỤC LỤC (Table of Contents), CÁC DANH MỤC BẢNG BIỂU (List of Tables), DANH MỤC HÌNH VẼ (List of Figures), DANH MỤC TỪ VIẾT TẮT / THUẬT NGỮ...**, **TUYỆT ĐỐI KHÔNG ĐƯỢC CHÈN PAGE BREAK** trước các đề mục này. Toàn bộ các dòng mục trong Mục lục và các Danh mục phải được trình bày nối tiếp, liên tục trên cùng trang/luồng văn bản theo chuẩn Dot Leader, chỉ sang trang khi bản thân khối Mục lục hoặc Danh mục tự động tràn trang tự nhiên.
    * Khi gán style cho đề mục trong Word hoặc Pandoc (`Heading 1`, `Heading 2` có `page_break_before = True`), phải bảo đảm các style dòng áp dụng trong khối Mục lục (`TOC 1`, `TOC 2`, `TOC 3`) hoặc các heading dùng trong khối Mục lục/Danh mục không bị kích hoạt thuộc tính ngắt trang (`page_break_before = False`).
  * **NGOẠI LỆ 2 — Giữa 2 Major Section liên tiếp không có nội dung ở giữa (Hình 1):**
    * **Tuyệt đối không chèn Page Break giữa hai Major Section nếu ở giữa không có nội dung:** Nếu giữa hai Major Section liên tiếp (ví dụ: `PHẦN 1` đi liền ngay trước `CHƯƠNG 1`, hoặc Tiêu đề Phần đi liền trước Chương đầu tiên của phần đó) **không có bất kỳ nội dung văn bản (body text), đoạn thuyết minh, bảng biểu hay hình ảnh nào ở giữa**, thì **TUYỆT ĐỐI KHÔNG ĐƯỢC CHÈN LỆNH NGẮT TRANG (PAGE BREAK)** giữa hai mục này.
    * **Quy chuẩn hiển thị đồng trang:** Major Section thứ nhất vẫn được ngắt trang sạch sẽ trước đó để bắt đầu trang mới, nhưng Major Section thứ hai phải xuất hiện ngay bên dưới trên **CÙNG MỘT TRANG ĐÓ** (với khoảng cách `Space Before: 12–18 pt`, `keep_with_next = True`).
    * **Mục tiêu:** Triệt tiêu 100% tình trạng tạo ra trang trắng bất thường chỉ chứa trơ trọi một dòng tiêu đề của Major Section thứ nhất (như lỗi trong *Hình 1*: Trang 8 chỉ có duy nhất dòng *"PHẦN 1: KIẾN TRÚC HỆ THỐNG VÀ TIẾN HÓA MÃ NGUỒN PROPCON"* rồi bỏ trống toàn bộ phần còn lại của trang, đẩy *"CHƯƠNG 1"* sang trang 9).
    * **Xử lý kỹ thuật trên Word/Pandoc:** Khi `Heading 1` và `Heading 2` đi liền nhau không có đoạn văn chen giữa, phải hủy thuộc tính `page_break_before` của `Heading 2` đó (`page_break_before = False` / gỡ `<w:pageBreakBefore/>`), đồng thời kích hoạt `keep_with_next = True` cho `Heading 1` để hai tiêu đề luôn gắn liền nhau trên cùng một trang.

* **Nghiêm cấm tuyệt đối dùng dấu gạch dài (Horizontal Rule):** **TUYỆT ĐỐI KHÔNG SỬ DỤNG ĐƯỜNG KẺ NGANG / DẤU GẠCH DÀI** (chẳng hạn `---` trong markdown, viền dưới đoạn văn `w:pBdr`, hoặc đường kẻ ngang phân cách) giữa các trang của tài liệu. Lệnh ngắt trang bắt buộc là ngắt trang thực sự trong Word/PDF.

#### 11.7.2. Quy chuẩn Mục lục (Table of Contents) và các Danh mục tra cứu (Figures, Tables, Glossary)

* **TUYỆT ĐỐI CẤM SỬ DỤNG BULLET (Hình 5):**
  * Trong Mục lục tổng thể, Danh mục hình vẽ, Danh mục bảng biểu, Danh mục từ viết tắt và ký hiệu, **NGHIÊM CẤM SỬ DỤNG CÁC KÝ HIỆU BULLET (dấu chấm tròn `•`, gạch đầu dòng `-`, ô vuông, v.v.)** như trong *Hình 5*.
* **Cấu trúc chuẩn Mục lục học thuật / kỹ thuật (Dot Leader TOC Standard):**
  * **Tên đề mục:** Căn lề trái, thụt lề cấp bậc rõ ràng theo phân cấp (Phần -> Chương -> Mục 1.1 -> Mục con 1.1.1).
  * **Dấu chấm dẫn dòng (Dot Leaders):** Bắt buộc có chuỗi các dấu chấm `.` kéo dài liên tục từ cuối tên mục tới sát số trang (`. . . . . . . . . . . . . . . . . . . . . . . .`).
  * **Đánh số trang ở cuối hàng:** Số trang của từng mục phải được **đánh số rõ ràng và căn thẳng hàng sát lề phải (Right-aligned page numbers)**.
  * **Cơ chế triển khai Word/PDF:** Sử dụng thuộc tính `Tab Stop` căn phải sát lề (15.5–16.0 cm trên giấy A4) với ký tự dẫn đường dạng chấm tròn (`w:tab w:val="right" w:leader="dot"`), hoặc trường mã TOC tự động (`w:fldSimple w:instr="TOC \o &quot;1-3&quot; \h \z \u"`).
  * **Mô hình định dạng chuẩn mực:**
    ```text
    THÔNG TIN PHIÊN BẢN VÀ KIỂM SOÁT TÀI LIỆU .................................................... 2
    TÓM TẮT KỸ THUẬT (EXECUTIVE SUMMARY) ........................................................ 3
    DANH MỤC HÌNH VẼ (LIST OF FIGURES) .......................................................... 4
    DANH MỤC BẢNG BIỂU (LIST OF TABLES) ......................................................... 5
    PHẦN 1: KIẾN TRÚC HỆ THỐNG VÀ TIẾN HÓA MÃ NGUỒN PROPCON ..................................... 6
        Chương 1: Tổng quan Kiến trúc và Cơ chế Vận hành ......................................... 7
            1.1. Luồng dữ liệu và Đường ống Phân tích ............................................ 8
            1.2. Các Module Hình học và Thủy động lực học ....................................... 12
    ```
  * **Quy chuẩn kỹ thuật bắt buộc cho Danh mục hình vẽ (LOF) và Danh mục bảng biểu (LOT):**
    * **Mỗi mục là một paragraph độc lập:** Mỗi Hình/Bảng bắt buộc phải được biểu diễn bằng một đoạn văn (`<w:p>`) riêng biệt. Tuyệt đối nghiêm cấm gộp nhiều hình/bảng vào cùng một đoạn văn đơn (như lỗi trong ảnh phản ánh của người dùng).
    * **Thuộc tính Tab Stop Dot Leader bản địa Word XML:**
      * Bắt buộc sử dụng thẻ Tab Stop căn phải (`w:val="right"`) với thuộc tính ký tự dẫn đường chấm tròn (`w:leader="dot"`).
      * Vị trí đặt Tab Stop trên khổ giấy A4 (rộng 21.0 cm, lề trái 2.5 cm, lề phải 2.0 cm) là sát mép lề phải của vùng in: **$16.5\text{ cm} = 9355\text{ dxa}$** (hoặc $16.0\text{ cm} = 9071\text{ dxa}$ nếu lề trái 3.0 cm).
      * Cấu trúc XML chuẩn: `<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9355"/></w:tabs>`.
    * **Thụt lề treo chống tràn dòng (Hanging Indent):**
      * Bắt buộc áp dụng thuộc tính thụt lề treo 1.2 cm (`<w:ind w:left="680" w:hanging="680"/>`). Dòng đầu tiên bắt đầu từ lề trái, nếu tiêu đề hình/bảng quá dài tự động rớt xuống dòng thứ 2 thì dòng thứ 2 sẽ thụt lề 1.2 cm (thẳng hàng sau nhãn `Hình X.Y.` hoặc `Bảng X.Y.`), và số trang vẫn được Tab Stop đẩy sát mép lề phải của dòng cuối cùng.
    * **Chèn ký tự Tab trước số trang:** Giữa phần tên tiêu đề và số trang bắt buộc ngăn cách bằng **ký tự Tab (`\t` / `<w:tab/>`)**. Tuyệt đối không được gõ chuỗi dấu chấm thủ công (`..........`) hoặc chèn các dấu cách bừa bãi.
    * **Căn lề và khoảng cách đoạn:**
      * Căn lề: **Căn trái (Left-aligned)** kết hợp right tab stop. **TUYỆT ĐỐI CẤM CĂN GIỮA (Center)** đối với các mục LOF/LOT. Không được để bộ phân loại DOCX nhầm lẫn các dòng trong LOF/LOT với Caption hình/bảng.
      * Giãn dòng: **1.15–1.2 lines**.
      * Khoảng cách đoạn: `Space Before: 2 pt`, `Space After: 2 pt`.
      * Phông chữ: **Times New Roman 11.0 pt**, **màu đen `#000000`**. Nhãn `Hình X.Y.` / `Bảng X.Y.` in đậm.
    * **Đồng bộ số trang chính xác:** Số trang trong LOF và LOT bắt buộc phải khớp 100% với số trang thực tế của hình vẽ và bảng biểu trong thân tài liệu (được đối chiếu kiểm tra thực tế bằng Word COM / PyMuPDF sau khi xuất).
    * **Mô hình định dạng chuẩn:**
      ```text
      Hình 2.1. Sơ đồ phân định ranh giới mã nguồn giữa PROPCON và OpenVSP .................... Trang 12
      Hình 3.1. Sơ đồ Master Call Graph chuỗi tạo hình hình học OpenVSP ........................ Trang 13
      Bảng 2.1. Hợp đồng dữ liệu và tham số giao tiếp giữa PROPCON và OpenVSP .................. Trang 12
      Bảng 3.1. Danh mục các tệp, lớp và vai trò chức năng trong mã nguồn OpenVSP C++ ............ Trang 14
      ```

#### 11.7.3. Quy chuẩn bắt buộc chống trùng lặp Mục lục (TOC), Danh mục Hình (LOF) và Danh mục Bảng (LOT) (Anti-Duplicate Two-Tier Standard)

* **Hiện tượng lỗi và nguyên nhân kỹ thuật cốt lõi (Root Cause):**
  1. *Lỗi soạn thảo Markdown:* Các Agent từ các phiên làm việc khác khi tạo bản thảo Markdown thường tự ý viết thêm danh sách mục lục tĩnh, sử dụng bullet (`•`, `-`), chèn chuỗi dấu chấm thủ công (`. . . . . .`) và tự điền số trang giả định bên dưới đề mục `MỤC LỤC TỔNG THỂ`, `DANH MỤC HÌNH VẼ`, `DANH MỤC BẢNG BIỂU`.
  2. *Lỗi không đồng bộ cấp độ tiêu đề:* Agent sử dụng `# MỤC LỤC`, `## MỤC LỤC` hoặc `# DANH MỤC HÌNH VẼ` thay vì đúng mẫu chuẩn, khiến các bộ lọc thông thường bỏ sót, để lọt toàn bộ khối văn bản tĩnh sang tệp Word DOCX.
  3. *Lỗi ngắt sớm vòng lặp dọn dẹp XML (DOCX Early Break Bug):* Khi chèn trường Dynamic TOC của Word (`w:fldSimple w:instr="TOC..."`), thuật toán dọn dẹp văn bản rác phía sau bị kích hoạt lệnh `break` nhầm ngay tại dòng đầu tiên do dòng đầu tiên của mục lục thủ công bắt đầu bằng chuỗi `BẢNG KIỂM SOÁT TÀI LIỆU...` hoặc `CHƯƠNG 1...`. Hậu quả là toàn bộ danh sách mục lục thủ công từ Markdown bị giữ lại nguyên vẹn phía sau trường Dynamic TOC, dẫn đến **Mục lục bị lặp lại 2 lần: lần 1 là Word Dynamic TOC, lần 2 là danh sách gõ tay bị vỡ dòng, lệch lề và chứa bullet lỗi**. Hiện tượng tương tự xảy ra với cả Danh mục Hình vẽ (LOF) và Danh mục Bảng biểu (LOT) khi các dòng XML mới chèn vào bị đè lên các dòng gõ tay cũ chưa được thanh lọc.

* **Quy tắc tuyệt đối khi soạn thảo bản thảo Markdown (Mandatory Authoring Rule for all Agents):**
  * Dưới các tiêu đề `## MỤC LỤC TỔNG THỂ`, `## DANH MỤC HÌNH VẼ`, `## DANH MỤC BẢNG BIỂU`:
    **TUYỆT ĐỐI NGHIÊM CẤM TỰ TAY VIẾT DANH SÁCH MỤC LỤC TĨNH, KHÔNG DÙNG BULLET (`•`, `-`), KHÔNG GÕ CHUỖI DẤU CHẤM THỦ CÔNG (`. . . . . .`), VÀ KHÔNG GÕ SỐ TRANG GIẢ**.
  * Cấu trúc bắt buộc trong bản thảo Markdown chỉ gồm tiêu đề chuẩn hóa và placeholder duy nhất:
    ```markdown
    ## MỤC LỤC TỔNG THỂ (TABLE OF CONTENTS)
    <!-- TOC -->

    ## DANH MỤC HÌNH VẼ (LIST OF FIGURES)
    <!-- LOF -->

    ## DANH MỤC BẢNG BIỂU (LIST OF TABLES)
    <!-- LOT -->
    ```
  * Toàn bộ nội dung Mục lục sẽ do Word Dynamic TOC Field tự động biên dịch; toàn bộ Danh mục Hình vẽ và Danh mục Bảng biểu sẽ do hàm `format_docx_strictly` trong `Document/common_docx_formatter.py` tự động kiến tạo qua thuật toán Pass-2 XML Tab Stop Dot Leader với 100% số trang thực tế.

* **Cơ chế phòng vệ 2 lớp bắt buộc trong công cụ chuẩn hóa `Document/common_docx_formatter.py` (Two-Tier Auto-Defense):**
  * **Lớp 1 — Bộ lọc tiền xử lý bản thảo Markdown (`prepare_markdown_manuscript`):** Sử dụng biểu thức chính quy (Regex) tự động nhận diện mọi biến thể tiêu đề (`#`, `##`, `###`, hoa/thường, có hoặc không có chữ `TỔNG THỂ`, tiếng Anh hoặc tiếng Việt). Tự động chuẩn hóa về tiêu đề chuẩn và **hủy bỏ 100% các dòng văn bản, bullet, dấu chấm thủ công tồn tại bên dưới** cho đến khi gặp tiêu đề kế tiếp.
  * **Lớp 2 — Bộ thanh lọc XML trong cấu trúc DOCX (`format_docx_strictly`):**
    - Khi chèn Word Dynamic TOC, tự động duyệt và xóa bỏ mọi đoạn văn bản thừa phía sau `p_toc` cho đến khi gặp đúng Tiêu đề Cấp 1/Cấp 2 thực sự của phần kế tiếp (`is_real_major_section_heading`). Thuật toán phân biệt rõ ràng giữa Tiêu đề thật sự (Heading Style, không chứa dấu chấm dẫn đường, không chứa số trang) và dòng mục lục rác để không bao giờ bị ngắt vòng lặp sớm.
    - Dưới `DANH MỤC HÌNH VẼ` và `DANH MỤC BẢNG BIỂU`: Tự động quét và xóa sạch 100% các đoạn văn bản rác cũ nằm trước tiêu đề kế tiếp trước khi chèn các dòng XML chuẩn với Tab Stop Dot Leader.

#### 11.7.4. Bố cục tham chiếu 3 trang (chỉ áp dụng riêng cho Báo cáo Nghiệm thu Kỹ thuật Cánh)

* **Phạm vi áp dụng giới hạn:** Bố cục tham chiếu 3 trang này **CHỈ ÁP DỤNG RIÊNG** cho các Báo cáo Nghiệm thu Kỹ thuật Cánh / Moay-ơ ngắn gọn (Technical Acceptance Report / Inspection Summary) có khuôn khổ tiêu chuẩn 3 trang.
* **Tuyệt đối không áp dụng máy móc:** Nghiêm cấm áp dụng khuôn khổ 3 trang cho các Báo cáo nghiên cứu thuật toán chuyên sâu, Báo cáo kỹ thuật tổng thể, Báo cáo kiến trúc hoặc Siêu báo cáo chương trình (vốn dài từ hàng chục đến 120 trang).
* **Cấu trúc 3 trang tiêu chuẩn khi lập Báo cáo Nghiệm thu Cánh:**
  * **Trang 1:** Tiêu đề báo cáo; Mục 1: Tổng quan và thủy động lực học; Công thức (1); Bảng 1: Thông số tính toán thiết kế (**bắt buộc giữ đầy đủ toàn bộ 8 dòng thông số**).
  * **Trang 2:** Mục 2: Hình học cánh và moay-ơ; Công thức (2); Bảng 2: Kích thước cánh theo bán kính (**bắt buộc giữ đầy đủ toàn bộ 11 dòng kích thước cánh**).
  * **Trang 3:** Mục 3: Kiểm tra CAD Solid và Bảng 3; Mục 4: Nghiệm thu hình học; Hình 1: Render 3D; Đoạn văn kết luận kỹ thuật.

#### 11.7.5. Nguyên tắc phân trang tuyệt đối

* Giữ các nhóm nội dung logic đi cùng nhau.
* **Tuyệt đối không xóa dòng bảng, cắt bớt dữ liệu, tóm tắt sai lệch để ép đủ số trang.**
* Nếu nội dung thực tế dài hơn, ưu tiên khả năng đọc và tính toàn vẹn dữ liệu. Điều chỉnh hợp lý khoảng cách, kích thước ảnh và độ rộng cột trước; nếu vẫn không thể bố trí đúng số trang mong muốn, phải báo cáo rõ nguyên nhân thay vì âm thầm cắt nội dung.

### 11.8. Các quy tắc chung cho DOCX/PDF

* Mặc định dùng giấy **A4**, hướng dọc (Portrait); chỉ dùng hướng ngang khi bảng quá rộng.
* Cấu hình lề chuẩn: Top 2.0 cm, Bottom 2.0 cm, Left 2.5–3.0 cm, Right 2.0 cm (hoặc theo chỉ định riêng của người dùng).
* Header, footer, số trang (11 pt TNR căn giữa chân trang) phải nhất quán toàn bộ tài liệu.
* Không để lại trường chưa cập nhật, trang trắng bất thường hoặc lỗi phân trang.
* Khi xuất PDF, phải giữ nguyên tối đa font chữ, màu nền `#800000`, đường viền đen 0.5 pt, công thức và bố cục của bản DOCX.
* Không tuyên bố rằng PDF giữ nguyên hoàn toàn định dạng nếu chưa kiểm tra file thực tế.

### 11.9. Quy tắc bảo toàn nội dung kỹ thuật

Khi người dùng chỉ yêu cầu định dạng hoặc xuất tài liệu:
* Không tự ý viết lại, tóm tắt hoặc xóa nội dung văn bản.
* Không thay đổi số liệu, đơn vị, công thức, ký hiệu, số thứ tự hoặc kết quả tính toán.
* Không xóa hàng/cột hoặc rút gọn bảng để đạt số trang mong muốn.
* Không tự tạo số liệu, hình CAD, kết quả kiểm tra hoặc kết luận kỹ thuật chưa có căn cứ.
* Nếu có xung đột giữa tính thẩm mỹ và độ chính xác, **ưu tiên tuyệt đối bảo toàn nội dung kỹ thuật**.

### 11.10. Quy trình 8 bước kiểm tra bắt buộc sau khi xuất

Mỗi lần tạo mới hoặc chỉnh sửa DOCX/PDF, AI phải thực hiện tuần tự:
1. **Kiểm tra Metadata, Tác giả & Phông chữ (Metadata & Typography Check):**
   - Xác minh 100% **Khối thông tin định danh / Metadata trên trang bìa (Mã tài liệu, Phiên bản, Tác giả, Chuyên ngành, Địa điểm & Thời gian...) LUÔN CĂN LỀ TRÁI (Left-aligned), tuyệt đối cấm căn đều Justify**, không thụt đầu dòng, loại bỏ hoàn toàn hiện tượng dãn khoảng cách trắng giữa các từ.
   - Xác minh 100% tài liệu **TUYỆT ĐỐI KHÔNG ĐỀ CẬP TÊN BẤT KỲ CÔNG TY/TẬP ĐOÀN NÀO TRÊN TRANG BÌA, HEADER, FOOTER, BẢNG KIỂM SOÁT HOẶC ĐƯỜNG DẪN LƯU TRỮ CHỨA TÊN CƠ QUAN (`G:\My Drive\VATC\Code`, `VATC/Code...`) (Hình 1)**. Bảo tồn nguyên vẹn tên viện nghiên cứu, trường đại học, tổ chức khoa học/tiêu chuẩn quốc tế (NASA, MIT, ITTC, IMO, ISO, AIAA, Carlton, ABS, DNV...) trong danh mục Tài liệu tham khảo và cơ sở lý thuyết khoa học.
   - Xác minh 100% không chứa số byte và dòng tệp thô trong các đoạn văn (`(X bytes, Y dòng)`) *(Hình 2)*.
   - Xác minh 100% các danh sách liệt kê trong thân bài sau dấu hai chấm (`:`) đều đã **cách dòng trống và tạo danh sách bullet gạch đầu dòng (`-`)**, không còn tình trạng viết dồn cục thành một đoạn văn như *Hình 3*; nếu có từ 2 lần liệt kê phân cấp trở lên (mục nhỏ của mục vừa), mục nhỏ cấp 2 **bắt buộc dùng dấu cộng (`+`)** như *Hình 1*. Không áp dụng bullet cho TOC, LOF, LOT, Glossary, công thức hay code block.
   - **Xác minh 100% danh sách đánh số theo thứ tự bước (Numbered Lists):** Bắt buộc mỗi bước `1.`, `2.`, `3.`... là một **paragraph độc lập**, có dòng trống phân cách trong markdown, thụt lề trái 1.0 cm, nhô đầu dòng hoặc treo (hanging indent) 0.5 cm (`left_indent = Cm(1.0)`, `first_line_indent = -Cm(0.5)`), tuyệt đối không dồn cục liên tiếp; các mục con cấp 2 dưới bước đánh số bắt buộc dùng dấu cộng (`+`), thụt lề 1.5 cm.
   - Tác giả ghi đúng: **Trần Hiếu Nghĩa**, Chuyên ngành: **Song ngành Kĩ thuật tàu thuỷ - Kĩ thuật hàng không**; Địa điểm cố định: **TP. Hồ Chí Minh**; Thời gian đúng theo thời gian hệ thống. Đúng Times New Roman, đúng cỡ chữ cho từng cấp, giãn dòng 1.2 lines, canh chữ bắt buộc là **Justify** (căn đều hai bên), thụt đầu dòng 1.0 cm (ngoại trừ khối metadata và code blocks luôn căn trái).
   - **Kiểm tra nghiêm ngặt 100% chữ của toàn bộ đề mục (đặc biệt là các mục reference nhỏ như 1.2.1, 1.2.1.1...), toàn bộ nội dung body text, và các đoạn thuyết minh mô tả code đều là MÀU ĐEN (`#000000`), tuyệt đối không dính màu xanh lam mặc định hoặc màu xanh lơ.**
2. **Kiểm tra Khối trích dẫn Code:** Đúng màu chữ trắng (`#FFFFFF`) trên nền đen (`#000000` hoặc `#1E1E1E`), phông Consolas/Courier New 9.5 pt, **căn lề trái**, giãn dòng đơn 1.0. Thuyết minh mô tả code phải có màu chữ đen (`#000000`).
3. **Kiểm tra Bảng biểu & Bắt buộc Bảng bemt_estimator cho Báo cáo CFD:**
   - Đúng màu nền đỏ thẫm `#800000`, chữ trắng in đậm, viền đen 0.5 pt, nội dung ô 9.5 pt căn giữa dọc.
   - **Kiểm tra màu sắc công thức trong Header Bảng biểu:** Toàn bộ công thức toán học OMML (`<m:oMath>`) nằm trong hàng tiêu đề bảng biểu (Table Header) bắt buộc phải mang màu trắng (`#FFFFFF`) và in đậm (Bold), cỡ chữ 9.5 pt. Tuyệt đối không để công thức mang màu đen mặc định (`#000000`) trên nền đỏ thẫm.
   - **Bắt buộc đối với mọi Báo cáo mô phỏng CFD (CFD Reports):** Xác minh 100% trong báo cáo **BẮT BUỘC PHẢI CÓ BẢNG BEMT_ESTIMATOR** (`RPMPerformanceEstimator` sweep table) thể hiện đầy đủ các thông số: RPM, Tip Mach, Chiều cao lớp biên $y_1$ ($y^+=1$), Lực đẩy BEMT, Mô men xoắn, Công suất, FOM, Ứng suất gốc cánh và Hệ số an toàn SF để làm cơ sở đối chuẩn trực tiếp với kết quả tính toán CFD (Mục 11.12). Tuyệt đối cấm xuất báo cáo CFD mà thiếu bảng đối chuẩn BEMT này.
4. **Kiểm tra Caption:** Tên bảng nằm **DƯỚI** bảng, tên hình nằm **DƯỚI** hình, in đậm và in nghiêng.
5. **Kiểm tra Toàn vẹn bảng:** Bảng giữ nguyên vẹn toàn bộ các hàng/cột, không tràn lề và không bị cắt cụt.
6. **Kiểm tra Vị trí Hình & Ép buộc kiểm tra định dạng Equation chuẩn Pandoc OMML (Bắt buộc kiểm tra 3 cấp):**
   - **Quy tắc bắt buộc đối với AI:** Trước khi xuất DOCX hoặc PDF từ bất kỳ báo cáo kỹ thuật nào, AI BẮT BUỘC phải thực hiện quy trình kiểm tra 3 cấp đối với định dạng Equation, tuyệt đối không được bỏ qua:
     * **Cấp 1 — Kiểm tra tệp nguồn Markdown:** Quét toàn bộ tệp nguồn Markdown, xác nhận 100% công thức toán độc lập được đặt trong khối `$$...$$` (có dòng trống trước/sau), toàn bộ ký hiệu/biến số nội dòng nằm trong `$..$`. **Kiểm tra phủ định (Zero Pseudo-code):** Tuyệt đối không còn bất kỳ công thức giả mã thô nào dạng `K_T = T / (rho * n^2 * D^4)` với dấu `/`, `*`, `^` hay tên chữ Hy Lạp không định dạng.
     * **Cấp 2 — Kiểm tra tệp DOCX (OMML XML Inspection):** Trước khi chuyển đổi sang PDF, AI bắt buộc phải mở/giải nén tệp `.docx` (kiểm tra `word/document.xml`), đếm tổng số thẻ `<m:oMath>` và `<m:oMathPara>`. **Yêu cầu bắt buộc: Số lượng thẻ OMML phải > 0 và khớp với số lượng công thức toán có trong tài liệu**. Nếu phát hiện công thức vẫn ở dạng văn bản thường (OMML = 0 hoặc thiếu hụt), AI phải lập tức dừng quy trình, kích hoạt lại Pandoc biên dịch chuẩn OMML, không được phép xuất PDF.
     * **Cấp 3 — Kiểm tra tệp PDF sau khi xuất:** Quét nội dung tệp PDF hoàn thiện, xác nhận không có bất kỳ đoạn mã LaTeX thô nào bị rò rỉ (`\frac`, `\rho`, `\qquad...`), không có công thức giả mã, phân số và ký hiệu Hy Lạp hiển thị sắc nét, chuẩn xác.
   - Hình ảnh căn giữa, không bị co kéo méo tỷ lệ; công thức toán độc lập căn giữa, số thứ tự căn phải.
7. **Kiểm tra Phân trang, Ngắt trang, Mục lục & Danh mục LOF/LOT (Page Break, TOC, LOF & LOT Check):**
   - Bắt buộc sang trang mới sạch sẽ trước mọi Major Section trong thân bài. Xác minh không xảy ra chồng lặp cả Hard Page Break lẫn `page_break_before = True` gây trang trắng thừa.
   - **Kiểm tra nghiêm ngặt 2 ngoại lệ bắt buộc:** (1) Trừ trường hợp các Major Section nằm ở trong MỤC LỤC, CÁC DANH MỤC BẢNG BIỂU, DANH MỤC HÌNH VẼ, DANH MỤC TỪ VIẾT TẮT... thì tuyệt đối không chèn Page Break mà phải trình bày nối tiếp liền mạch; (2) Trừ trường hợp giữa hai Major Section liên tiếp không có nội dung ở giữa (như `PHẦN 1` đi liền trước `CHƯƠNG 1` trong *Hình 1*) thì tuyệt đối không ngắt trang giữa chúng mà phải hiển thị cùng nhau trên một trang, triệt tiêu trang trắng chỉ có 1 dòng tiêu đề. Tuyệt đối không sử dụng dấu gạch dài (`---` hoặc horizontal rule).
   - **Kiểm tra Mục lục tổng thể (TOC), Danh mục hình vẽ (LOF) và Danh mục bảng biểu (LOT):**
     * 100% không dùng bullet *(Hình 5)*.
     * **100% mỗi mục LOF/LOT là một paragraph độc lập** (tuyệt đối cấm gộp chung nhiều mục vào một đoạn văn).
     * Bắt buộc sử dụng native Right Tab Stop có dot leader tại mép phải vùng in (16.5 cm / `w:pos="9355"`), có hanging indent 1.2 cm để dòng tiêu đề thứ 2 tự động thụt lề thẳng hàng sau nhãn `Hình X.Y.` hoặc `Bảng X.Y.`.
     * **Tuyệt đối cấm căn giữa** cho các dòng LOF/LOT (phải căn trái kết hợp tab stop).
     * Dấu chấm `. . . .` kéo dài liên tục tới số trang căn sát mép lề phải, số trang khớp 100% với vị trí thực tế của hình/bảng trong tài liệu.
8. **Kiểm tra Văn phong Humanizer, File PDF & Báo cáo trung thực:** Xác minh toàn bộ văn bản đã được tinh lọc qua Humanizer (triệt tiêu các AI tells, lời văn tự nhiên, đúng giọng văn kỹ thuật, không có câu kết sáo rỗng hay thế đối lập giả tạo). Mở kiểm tra trực quan các trang có bảng, hình, code, mục lục và công thức để phát hiện sai lệch định dạng. Sửa và xuất lại nếu có lỗi; không tuyên bố đã kiểm tra trực quan nếu chưa thực sự thực hiện.

### 11.11. Quy chuẩn sử dụng Master Formatter Engine dùng chung (Document/common_docx_formatter.py)

#### 11.11.1. Nguyên nhân cốt lõi và mục tiêu chuẩn hóa
- **Nguyên nhân cốt lõi của các lỗi định dạng trước đây:** Trong quá trình phát triển, các Agent thường tự viết lại các script build riêng lẻ (như `build_report_docx.py`, `build_hybrid_report_docx.py`...), dẫn đến việc sao chép thiếu sót logic, bỏ quên Dynamic TOC, quên gán Tab Stop Dot Leader cho Danh mục hình/bảng (LOF/LOT), căn giữa nhầm danh mục, dồn cục paragraph hoặc tạo ra các trang trắng thừa do xung đột ngắt trang.
- **Mục tiêu:** Đóng gói toàn bộ logic hậu xử lý DOCX/PDF, chuẩn hóa bản thảo, kiểm soát chất lượng Equation OMML, ngắt trang Major Section và giải quyết số trang 2-Pass vào **DUY NHẤT MỘT MASTER ENGINE DÙNG CHUNG**:
  `PROPCON/Document/common_docx_formatter.py`

#### 11.11.2. Quy định bắt buộc cho mọi Agent và phiên làm việc tương lai
1. **NGHIÊM CẤM TUYỆT ĐỐI:** Không một Agent nào được phép tự viết lại hàm/script định dạng DOCX riêng lẻ, chắp vá hoặc bôi đen XML thủ công ngoài module dùng chung.
2. **BẮT BUỘC TÁI SỬ DỤNG:** Tất cả các tác vụ xuất báo cáo DOCX/PDF trong toàn dự án PROPCON bắt buộc phải import và điều phối thông qua hàm `build_standard_document(...)` từ `Document.common_docx_formatter`.
3. **CẤU TRÚC SCRIPT BUILD CHUẨN MỰC TỐI GIẢN (~30 dòng):** Mọi script build báo cáo trong tương lai chỉ cần khai báo metadata và gọi hàm điều phối:

```python
# -*- coding: utf-8 -*-
import os
import sys

BASE_DIR = r"G:\My Drive\PROPCON2.5"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from Document.common_docx_formatter import build_standard_document

DOC_DIR = os.path.join(BASE_DIR, "Document", "<Tên_Thư_Mục_Tiếng_Anh>", "doc")
PDF_DIR = os.path.join(BASE_DIR, "Document", "<Tên_Thư_Mục_Tiếng_Anh>", "pdf")

SRC_MD = os.path.join(DOC_DIR, "<Ten_Bao_Cao>.md")
TARGET_DOCX = os.path.join(DOC_DIR, "<Ten_Bao_Cao>.docx")
TARGET_PDF = os.path.join(PDF_DIR, "<Ten_Bao_Cao>.pdf")

# Khai báo danh mục Hình và Bảng (tiêu đề sạch, không chứa dấu chấm thủ công)
FIGS_META = [
    ("Hình 1.1.", "Tên hình ảnh 1"),
    ("Hình 2.1.", "Tên hình ảnh 2")
]
TBLS_META = [
    ("Bảng 1.1.", "Lịch sử soát xét và kiểm soát tài liệu"),
    ("Bảng 2.1.", "Bảng tham số kỹ thuật")
]

# Danh sách tiêu đề Major Sections cần ngắt trang sạch sẽ (page_break_before = True)
PAGE_BREAK_TITLES = [
    "BẢNG KIỂM SOÁT TÀI LIỆU", "TÓM TẮT KỸ THUẬT", "MỤC LỤC TỔNG THỂ",
    "DANH MỤC HÌNH VẼ", "DANH MỤC BẢNG BIỂU", "DANH MỤC TỪ VIẾT TẮT",
    "CHƯƠNG 1:", "CHƯƠNG 2:", "TÀI LIỆU THAM KHẢO"
]

if __name__ == "__main__":
    build_standard_document(
        src_md=SRC_MD,
        target_docx=TARGET_DOCX,
        target_pdf=TARGET_PDF,
        figs_meta=FIGS_META,
        tbls_meta=TBLS_META,
        content_start_page=None, # Tự động phát hiện Chương 1 / Phần 1
        page_break_titles=PAGE_BREAK_TITLES,
        cover_title_keywords=["TÊN BÁO CÁO CHÍNH"],
        verify_img_prefix="verify_page",
        sync_dirs=[os.path.dirname(DOC_DIR)]
    )
```

#### 11.11.3. Các tính năng tự động được đảm bảo bởi Master Engine
Khi sử dụng `common_docx_formatter.py`, toàn bộ các tiêu chí kỹ thuật sau được tự động thực thi 100%:
1. **Word Dynamic TOC:** Tự động chèn mã trường native `<w:fldSimple w:instr="TOC \o &quot;1-3&quot; \h \z \u"/>` phân cấp đề mục mượt mà, có dot leader và số trang căn phải.
2. **Native LOF & LOT:** Tự động tạo từng đoạn văn `<w:p>` độc lập cho mỗi hình/bảng, tích hợp Right Tab Stop ($16.5\text{ cm} / 9355\text{ dxa}$) với ký tự dẫn đường dot leader và hanging indent $1.2\text{ cm} / 680\text{ dxa}$. Tuyệt đối căn trái, không bị dính dòng hay căn giữa.
3. **Major Section Page Breaks:** Tự động áp dụng `page_break_before = True` sạch sẽ cho các chương mục lớn; tự động xử lý 2 ngoại lệ bắt buộc (không chèn ngắt trang trong Mục lục/Danh mục và không chèn ngắt trang giữa 2 tiêu đề đi liền nhau không có nội dung).
4. **Metadata Left-Alignment:** Bắt buộc căn lề trái (Left-aligned) cho toàn bộ khối định danh trang bìa và bảng kiểm soát.
5. **Định dạng Bảng biểu:** Nền hàng tiêu đề đỏ thẫm `#800000`, chữ trắng đậm, viền đen 0.5 pt (`w:sz="4"`), lặp tiêu đề `w:tblHeader`, chống tách dòng `w:cantSplit`, caption in nghiêng đậm nằm ngay bên dưới bảng.
6. **Định dạng Code Block:** Phông Consolas 9.5 pt, màu chữ trắng trên nền xám đen `#1E1E1E`, lề trái 0.5 cm, giãn dòng 1.0, chữ thuyết minh mô tả code bắt buộc màu đen `#000000`.
7. **Quality Gate Equation 3 cấp:** Tự động kiểm tra XML thẻ `<m:oMath>` và `<m:oMathPara>`, bảo đảm 100% công thức đạt chuẩn Word Equation OMML, chặn đứng công thức giả mã thô.
8. **2-Pass Exact Page Resolution:** Tự động dùng PyMuPDF quét số trang thực tế của từng hình vẽ và bảng biểu trong file PDF Pass 1, sau đó tái biên dịch sạch và áp dụng số trang chính xác 100% vào tài liệu hoàn thiện (Pass 2).
9. **Visual Verification Images:** Tự động render 8 trang đầu của tài liệu xuất ra thành ảnh PNG 150 DPI tại `Document/IllustrativeData/` để kiểm định trực quan.
10. **Tự động phòng vệ phân cách danh sách (List Spacing Defense):** Hàm `prepare_markdown_manuscript` tự động nhận diện và chèn dòng trống (`blank line`) phân cách trước và sau các khối danh sách (`- `, `* `, `+ `, `\d+\. `). Cơ chế này loại bỏ hoàn toàn nguy cơ Pandoc xem danh sách là lazy continuation lines và dồn cục toàn bộ danh sách vào đoạn văn trước đó, đồng thời triệt tiêu lỗi kéo dãn khoảng trắng bất thường của chế độ căn đều hai bên (Word Justified white-space river).

### 11.12. Quy chuẩn bắt buộc bổ sung Bảng bemt_estimator khi lập báo cáo CFD (Mandatory BEMT Estimator Benchmark Table for All CFD Reports)

* **Quy tắc bắt buộc bất biến:** Kể từ thời điểm ban hành, trong bất kỳ nhiệm vụ nào người dùng yêu cầu tạo mới, cập nhật, biên dịch hoặc xuất **Báo cáo mô phỏng CFD** (CFD Simulation Technical Report / Báo cáo Thủy động lực học CFD) cho chân vịt tàu thủy, rotor hoặc mô hình cánh công tác trong toàn dự án PROPCON:
  * **BẮT BUỘC PHẢI BỔ SUNG BẢNG BEMT_ESTIMATOR** (`RPMPerformanceEstimator` sweep table) vào nội dung báo cáo để làm cơ sở đối chuẩn thiết kế (baseline benchmark) và phân tích so sánh thủy động lực học chuyên sâu.
  * Tuyệt đối không được phép xuất báo cáo CFD chỉ có kết quả mô phỏng Navier-Stokes đơn lẻ mà thiếu dữ liệu đối chứng của mô hình lý thuyết BEMT.
* **Cấu trúc trường thông số bắt buộc trong Bảng bemt_estimator:**
  Bảng `bemt_estimator` phải được trích xuất trực tiếp từ mô-đun `bemt.performance_estimator.RPMPerformanceEstimator` (hoặc tính toán quét qua dải RPM thiết kế của bài toán) và thể hiện đầy đủ tối thiểu các cột thông số sau:
  1. **Tốc độ quay trục ($N$ [RPM]):** Quét qua dải vận tốc vận hành từ thấp đến cao (tối thiểu 8–10 điểm RPM bao gồm điểm tốc độ thiết kế định mức).
  2. **Vận tốc Mach mút cánh ($	ext{Tip Mach}$):** Xác định ngưỡng nén được của dòng chảy tại mút cánh.
  3. **Chiều cao lớp biên phần tử đầu tiên ($y_1$ [mm]):** Tính toán theo công thức ước lượng lớp biên rối bám sát bề mặt cánh tương ứng với tiêu chuẩn $y^+ = 1.0$ cho mạng lưới CFD nhớt (Prandtl/Schlichting skin friction).
  4. **Lực đẩy BEMT ($T$ [N]):** Lực đẩy dự báo bởi mô hình lý thuyết xung lượng phần tử cánh 2D.
  5. **Mô men xoắn BEMT ($Q$ [N·m]):** Mô men cản quay trên trục.
  6. **Công suất trục yêu cầu ($P$ [kW]):** Công suất cơ học truyền động $P = Q \cdot \omega$.
  7. **Hệ số chất lượng tạo lực ($	ext{Figure of Merit}$ / $	ext{FOM}$ [N/kW]):** Hiệu quả sinh lực đẩy trên một đơn vị công suất tiêu thụ ($T/P$).
  8. **Ứng suất uốn tổng hợp tại gốc cánh ($\sigma_{	ext{comb}}$ [MPa]) & Hệ số an toàn ($	ext{SF}$):** Phân tích độ bền kết cấu sơ bộ theo tiêu chuẩn phân cấp tàu DNV/ABS.
* **Định dạng và Tích hợp Bảng biểu:**
  * Bảng phải tuân thủ nghiêm ngặt định dạng quy chuẩn của dự án: Nền hàng tiêu đề đỏ thẫm `#800000`, chữ trắng đậm, viền đen mảnh 0.5 pt (`w:sz="4"`), lặp tiêu đề `tblHeader` và chống ngắt hàng `cantSplit`.
  * Chú thích bảng đặt **ngay bên dưới bảng**, in đậm nghiêng (ví dụ: `*Bảng 1.2: Bảng ước lượng đặc tính thủy động lực học BEMT và độ dày lớp biên lưới CFD qua dải tốc độ quay (BEMT Performance Estimator Sweep Table).*`).
  * Khai báo đầy đủ trong danh mục `TBLS_META` của script build để tự động chèn vào Danh mục bảng biểu (LOT) với dot leader và số trang chính xác 100%.
* **Yêu cầu phân tích đối chiếu bắt buộc trong báo cáo:**
  * Tại chương kết quả mô phỏng (Chương 4) hoặc chương phân tích sai lệch vật lý (Chương 5), tác giả báo cáo **BẮT BUỘC phải đối chiếu số học trực tiếp giữa giá trị tính toán CFD Navier-Stokes 3D với giá trị dự báo từ bảng `bemt_estimator`** tại đúng điểm tốc độ thiết kế (RPM) và vận tốc dòng tới ($V_\infty$).
  * Phải tách biệt rõ ràng độ chênh lệch giữa: (1) Kết quả CFD so với Mục tiêu thiết kế ban đầu ($T_{\mathrm{target}}$), và (2) Kết quả CFD so với Giá trị ước lượng của mô hình BEMT ($T_{\mathrm{BEMT}}$).
  * Giải trình cơ chế vật lý (hiệu ứng xoáy mút cánh 3D, co thắt luồng tia, ma sát nhớt diện tích ướt 3D và dòng chảy ly tâm lớp biên) giải thích sự khác biệt giữa hai mô hình tính toán.

### 11.13. Quy tắc bảo vệ ký hiệu `$` trên PowerShell và Cổng kiểm toán Equation đa tầng (`/checkformat`)

1. **Cấm viết chuỗi LaTeX `$...$` trong tham số `python -c "..."` trên PowerShell:** Mọi kịch bản sinh đồ thị Matplotlib chứa định dạng toán học (`$K_T$`, `$10K_Q$`, `$\eta_0$`, `$\omega$`, `$J$`) bắt buộc phải lưu thành tệp `.py` riêng (dùng raw string `r"$...$"`) rồi chạy `python script.py`, tuyệt đối không truyền trực tiếp qua `python -c "..."` để tránh PowerShell nội suy biến `$` làm hỏng nhãn đồ thị.
2. **Rà soát Equation trên toàn bộ đồ thị PNG:** Mọi biến số vật lý, hệ số không thứ nguyên, ký tự Hy Lạp ($\omega, k, \rho, \eta_0, \Delta K_T$) và chỉ số trên/dưới trong chú giải (legend), nhãn trục và nhãn mốc của tất cả đồ thị (kể cả đồ thị hội tụ phần dư và biểu đồ sai số) phải dùng math mode chuẩn và được kiểm tra trực quan bằng `read_file`.
3. **Cổng kiểm toán DOCX Equation (`check_docx_format.py` / `/checkformat`):** Trước khi kết luận hoàn tất bất kỳ báo cáo `.docx`/`.pdf` nào, bắt buộc chạy kiểm toán toàn văn bản bản `.docx` (bao gồm cả Danh mục Hình vẽ LOF, Danh mục Bảng biểu LOT, Table, Caption, Header/Footer) để bảo đảm `0` công thức/ký hiệu toán học bị sót ngoài thẻ `<m:oMath>`, tự động chuyển đổi lại qua Pandoc OMML và tái xuất PDF qua Word COM nếu phát hiện sót.

## 12. QUY CHUẨN XỬ LÝ & TRÍCH XUẤT TÀI LIỆU PDF CHUYÊN NGHIỆP (/pdfanalyze)

### 12.1. Phạm vi kích hoạt và mục đích sử dụng
- Skill `/pdfanalyze` là hệ thống Document Intelligence chuẩn công nghiệp duy nhất được kích hoạt khi:
  * Người dùng nhập lệnh `/pdfanalyze`, yêu cầu phân tích, bóc tách giáo trình đại học, đề cương ôn thi, bài báo khoa học.
  * Xử lý tài liệu kỹ thuật hàng không, cơ học chất lưu (CFD), thủy động học tàu thủy và thiết kế chân vịt có mật độ công thức toán, bảng thông số hoặc sơ đồ vector cao.
  * Xử lý tài liệu scan, tài liệu đa cột (2-3 columns), hoặc PDF có nguy cơ lỗi font/mã hóa.
- Mọi tác vụ xử lý PDF nặng đều được cô lập trong môi trường ảo:
  `C:\Users\PC\.gemini\antigravity\envs\pdfanalyze_env\Scripts\python.exe`
  Tuyệt đối không can thiệp hoặc gây xung đột với môi trường gốc và các gói CAD/khoa học của PROPCON.

### 12.2. Nguyên tắc bất biến: Zero-Hallucination & Bảo toàn sự thật
- Tuyệt đối không suy đoán, phóng đại hoặc bịa đặt công thức toán học, số liệu thực nghiệm hay hình ảnh không có trong tài liệu.
- Mọi định lý, phương trình, số liệu bảng biểu và nhận định kỹ thuật khi trích xuất hoặc tổng hợp bắt buộc phải gắn nhãn định vị trang nguồn: `[Trang X]` hoặc `[Page X]`.
- Khi công thức bị mờ hoặc không thể xác minh với độ tin cậy cao, bắt buộc gắn cờ `UNVERIFIED` kèm ảnh cắt trực tiếp từ trang PDF (`equations/eq_...png`) để người dùng đối chiếu.

### 12.3. Quy trình Quality Gate & Tự phục hồi (Self-Healing)
- Trước khi cho phép Gravity tổng hợp nội dung, tài liệu phải vượt qua bộ kiểm định chất lượng độc lập **Quality Gate** với 5 tiêu chí:
  1. *Tính đầy đủ (Completeness):* Kiểm tra toàn bộ các trang, phát hiện trang trống hoặc thiếu text layer.
  2. *Hình ảnh & Đồ họa (Images & Vector Graphics):* Kiểm tra tệp tồn tại trên đĩa, kích thước, phân biệt ảnh raster nhúng và sơ đồ vẽ bằng nét vector.
  3. *Bảng biểu (Tables):* Kiểm tra số hàng/cột, tính đồng nhất của tiêu đề và dữ liệu số, xuất tệp CSV kiểm chứng độc lập.
  4. *Công thức toán học (Equations):* Kiểm tra tính cân bằng ngoặc, ký hiệu Hy Lạp, toán tử và tạo ảnh cắt crop độ phân giải cao.
  5. *Bố cục & Thứ tự đọc (Reading Order):* Phục hồi đúng thứ tự đọc các cột văn bản, không làm đứt đoạn câu từ.
- Cơ chế Self-Healing tự động kích hoạt lượt quét bổ sung bằng Neural OCR (RapidOCR) cho các trang scan hoặc PDFPlumber cho các bảng biểu chưa trích xuất đủ trước khi chốt trạng thái `PASS` hoặc `WARNING`.

### 12.4. Tiêu chuẩn định dạng tổng hợp Gravity
- Bản tổng hợp lý thuyết (`extracted_text.md`), đề cương ôn thi (`study_guide.md`), danh mục phương trình (`equation_catalog.md`) và bảng biểu (`data_tables.md`) phải tuân thủ nghiêm ngặt bảng màu nhận diện đỏ thẫm `#800000`, phân cấp đề mục rõ ràng và liên kết trực tiếp tới các tệp minh chứng trong thư mục `pdfanalyze_output/`.
## 13. QUY CHUẨN CHẤT LƯỢNG SƠ ĐỒ KHOA HỌC VÀ HÌNH VẼ KỸ THUẬT (SCIENTIFIC DIAGRAM AND FIGURE QUALITY STANDARDS)

### 13.1. Mục tiêu và Nguyên tắc cốt lõi

* **Vấn đề cần giải quyết triệt để:** Các sơ đồ kỹ thuật, hình minh họa khoa học do AI tạo ra thường xuyên gặp lỗi bố trí nghiêm trọng: văn bản chồng đè lên nhau, phương trình toán học đè lên đường cong hình học/vector lực, nhãn ký hiệu nằm đè lên đầu mũi tên, đường dóng/đường dẫn chú thích cắt ngang qua công thức, khoảng cách giữa các phần tử quá hẹp gây rối mắt và làm suy giảm nghiêm trọng tính chính xác khoa học.
  * *Ví dụ điển hình cần triệt tiêu:* Sơ đồ tam giác vận tốc và phân tích vector lực trên tiết diện cánh chân vịt (airfoil section), trong đó các nhãn $dL, dD, dT, dF_t$, góc dòng chảy $\beta_w$, vận tốc tương đối $W = \sqrt{(V_\infty + V_a)^2 + (\Omega r - V_t)^2}$ và phương trình phân tích lực $dT = dL\cos\beta_w - dD\sin\beta_w$, $dF_t = dL\sin\beta_w + dD\cos\beta_w$ bị in nghiêng đè xiên chéo lên chính các mũi tên vector lực, đè xuyên qua thân biên dạng cánh và dính chùm vào nhau.
* **Nguyên tắc cốt lõi: PREVENT BY DESIGN, VERIFY BY OUTPUT.**
  * Ngăn chặn lỗi ngay từ khâu quy hoạch không gian (layout allocation) và kiểm tra va chạm (collision detection), tuyệt đối không để xảy ra tình trạng tạo hình cẩu thả rồi phó mặc cho người dùng tự đọc hoặc chỉ sửa chữa chắp vá sau khi đã xuất bản.
  * Ưu tiên tuyệt đối khả năng đọc (readability), tính rõ ràng thị giác (visual clarity) và tính chuẩn xác khoa học (scientific accuracy).

### 13.2. Quy tắc bố trí văn bản và công thức (Text & Formula Layout Rules)

1. **Tuyệt đối không chồng lấn (Zero-Overlap Policy):** Không để bất kỳ hai nhãn (labels), công thức toán học (formulas), đoạn văn thuyết minh hoặc đường chú thích nào chồng đè lên nhau, dù chỉ là một phần ký tự.
2. **Không đặt chữ đè lên đường nét hình học:** Không đặt văn bản trực tiếp lên đường biểu diễn (curves), đường kích thước (dimension lines), đường dóng tham chiếu hoặc thân/đầu mũi tên vector, trừ khi đó là quy ước đồ họa kỹ thuật có chủ đích rõ ràng và bắt buộc phải có khoảng đệm nền trắng (white background padding / halo mask) để bảo đảm đọc chữ rõ ràng 100%.
3. **Thiết lập khoảng đệm an toàn (Padding & Clearance):** Luôn duy trì khoảng cách đệm tối thiểu (margin/padding) giữa văn bản/công thức với các đối tượng hình học xung quanh, biên dạng vật thể và các đường gióng kỹ thuật.
4. **Xử lý công thức dài:** Đối với các phương trình hoặc biểu thức giải tích dài, chủ động ngắt dòng hợp lý tại các toán tử ($+, -, =, \times$), tách thành nhiều dòng hoặc bố trí trong một khối khung chú giải riêng biệt (callout box / formula card); tuyệt đối không ép nguyên một công thức dài vào không gian hẹp giữa các vector.
5. **Kích thước phông chữ chuẩn mực:** Không được phép thu nhỏ kích thước chữ quá mức (dưới 8 pt) chỉ để nhồi nhét nội dung vào một góc hình hẹp. Nếu không đủ chỗ, phải mở rộng khung canvas hoặc phân bổ lại bố cục.
6. **Nhất quán về kiểu dáng (Typography Consistency):** Các nhãn cùng cấp phân loại (ví dụ: các vector vận tốc, các vector lực, các góc hình học) phải có kích thước phông, kiểu chữ (font family, weight) và quy ước màu sắc đồng nhất xuyên suốt sơ đồ.
7. **Phân vùng thị giác và luồng đọc hợp lý:** Ưu tiên phân chia hình vẽ thành các vùng chức năng rõ ràng: vùng hình học cốt lõi, vùng vector động học/động lực học, vùng chú giải ký hiệu và vùng công thức toán học.

### 13.3. Quy tắc cho mũi tên, vector vật lý và đường chú thích (Vectors & Leader Lines)

1. **Phân định rõ ràng bản chất đường nét:**
   * *Vector vật lý (Lực, Vận tốc, Gia tốc, Mô-men):* Nét đậm rõ nét, có đầu mũi tên đặc (solid arrowhead), màu sắc phân biệt theo đại lượng (ví dụ: Xanh dương cho Lực nâng $dL$, Cam cho Lực cản $dD$, Tím cho Lực đẩy $dT$, Đỏ cho Vận tốc $W$).
   * *Đường kích thước & Đường dóng tham chiếu:* Nét mảnh (thin line) hoặc nét đứt (dashed/dotted line), màu xám trung tính hoặc màu nhạt hơn vector chính.
   * *Đường chú thích (Leader lines):* Nét mảnh, có thể có chấm tròn neo (anchor point) tại đối tượng được chỉ định.
2. **Vị trí nhãn vector:** Nhãn của vector phải đặt gần thân hoặc gần đầu mũi tên tương ứng nhưng tuyệt đối không che lấp đầu mũi tên, không đè lên điểm gốc đặt lực và không che khuất các đối tượng quan trọng lân cận.
3. **Điều phối cụm vector dày đặc:** Khi nhiều vector xuất phát từ cùng một điểm gốc (như tâm khí động / điểm đặt lực của profile) hoặc tập trung trong một góc hẹp:
   * Chủ động kéo dãn góc nhìn, sử dụng đường dóng phụ trợ (offset reference lines) hoặc đường dẫn chú thích (callout leaders).
   * Điều chỉnh vị trí nhãn so le hoặc bố trí nhãn theo vòng cung ngoài để tránh va chạm.
4. **Triệt tiêu giao cắt giữa các đường chú thích:** Hạn chế tối đa việc các đường chú thích cắt chéo nhau. Trong trường hợp bất khả kháng, phải điều chỉnh góc nghiêng hoặc sử dụng cầu nối đồ họa (line jump / bridge) để người đọc không bị nhầm lẫn đối tượng được trỏ tới.
5. **Không xuyên qua ký hiệu toán học:** Tuyệt đối không để bất kỳ đường dóng, trục tọa độ hay đường chú thích nào chạy xuyên qua giữa một công thức, ký hiệu Hy Lạp, chỉ số dưới (subscript) hoặc số mũ (superscript).
6. **Kiểm tra chuyên biệt cho góc và cung đo góc:** Với các sơ đồ có đo góc (như góc bước $\theta$, góc dòng chảy $\beta$, góc tấn $\alpha$, góc trượt $\beta_w$):
   * Cung đo góc (arc) phải rõ ràng, mũi tên hai đầu chuẩn xác, nhãn góc đặt ngay cạnh cung tròn nhưng không dính vào cung hoặc các đường tạo góc.
   * Phân biệt rõ hình chiếu thành phần lực và các góc lượng giác đi kèm.

### 13.4. Quy tắc bảo toàn tính đúng đắn khoa học và kỹ thuật (Physical & Scientific Integrity)

1. **Bảo toàn quy ước vật lý và cơ học:** Giữ nguyên 100% ý nghĩa vật lý, hệ tọa độ (thuận/nghịch), quy ước chiều quay, hướng vector lực, đơn vị đo lường và các ký hiệu chuẩn mực của ngành (ITTC, NASA, AIAA, SNAME).
2. **Không bóp méo khoa học vì mục đích thẩm mỹ:** Nghiêm cấm việc tùy tiện xoay đổi hướng vector, thay đổi vị trí điểm đặt lực, hoặc bóp méo tỷ lệ hình học thực tế chỉ để "né" vị trí đặt chữ. Nếu không gian bị chật, phải giải quyết bằng cách dời chữ hoặc mở rộng canvas, không được dời sai vector vật lý.
3. **Phân định rạch ròi đại lượng và biểu thức:** Phân biệt rõ nhãn định danh đại lượng ($dL, dD, dT, dF_t$) với biểu thức toán học định lượng ($dL = \frac{1}{2}\rho W^2 C_L c\,dr$). Tránh viết lẫn lộn khiến sơ đồ vừa rối vừa khó theo dõi.
4. **Hiển thị toán học chuẩn mực:** Toàn bộ công thức trên hình vẽ phải tuân thủ đúng ký hiệu LaTeX chuẩn, phân số rõ ràng, chỉ số trên/dưới hiển thị đúng cấp độ, không dùng ký hiệu giả mã thô (như `dL*sin(beta)` hay `W=sqrt(...)`).
5. **Kỹ thuật phân rã sơ đồ quá tải (Decomposition Strategy):** Khi một sơ đồ chứa quá nhiều thông tin đồng thời (vừa hình học profile, vừa tam giác vận tốc, vừa đa giác lực, vừa phân bố áp suất):
   * Bắt buộc tách thành các hình con liên hoàn (Subfigures: Hình A - Tam giác vận tốc dòng chảy, Hình B - Phân tích hệ vector lực khí động).
   * Hoặc sử dụng bảng chú giải ký hiệu và bảng công thức thành phần lực đặt riêng biệt bên cạnh hoặc phía dưới hình vẽ.

### 13.5. Quy chuẩn tùy biến theo công cụ tạo hình (Tool-Specific Guidelines)

1. **Đối với Mermaid Diagrams:**
   * Kiểm soát độ dài văn bản trong mỗi node; chủ động ngắt dòng `<br/>` cho các nhãn dài.
   * Sử dụng classDef và style để tạo padding, margin và màu sắc tương phản rõ nét.
   * Điều chỉnh hướng đồ thị (`flowchart TD`, `flowchart LR`) phù hợp để tránh việc các đường liên kết (edges) đan chéo dày đặc.
2. **Đối với Vector Graphics (SVG / Canvas):**
   * Bắt buộc xác định bounding box của từng phần tử `<text>` trước khi định vị; duy trì khoảng cách đệm `dx`, `dy` an toàn.
   * Sử dụng thuộc tính `text-anchor="middle"`, `"start"`, hoặc `"end"` có tính toán thay vì gắn tọa độ cứng cảm tính.
   * Tận dụng thẻ `<filter>` tạo hiệu ứng halo nền trắng mờ (stroke mỏng cùng màu nền) sau lưng chữ khi bắt buộc phải băng qua vùng có lưới tọa độ.
3. **Đối với Matplotlib / Python Plotting:**
   * Tuyệt đối không hardcode tọa độ chữ `ax.text(x, y)` mà không tính toán đến dải hiển thị `xlim`, `ylim`.
   * Bắt buộc sử dụng `annotate()` kết hợp với `xytext`, `arrowprops` hợp lý, hoặc sử dụng các thư viện chống va chạm tự động như `adjustText` khi vẽ mây điểm có nhãn.
   * Luôn thiết lập `bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none", alpha=0.85)` khi nhãn nằm gần các đường cong dữ liệu phức tạp.
   * Sử dụng `plt.tight_layout()` hoặc `bbox_inches="tight"` khi lưu ảnh PNG để không bị cắt xén biên ngoài.
4. **Đối với LaTeX / TikZ:**
   * Sử dụng triệt để các thuộc tính định vị tương đối (`above right of=...`, `node[pos=0.5, above=2pt]`).
   * Bố trí các phép chiếu góc bằng thư viện `angles` và `quotes` chuẩn của TikZ.
5. **Đối với Hình ảnh/Sơ đồ sinh bởi AI Generative Tools:**
   * **Tuyệt đối không tin tưởng mặc định:** AI tạo ảnh thường xuyên hallucinate chữ viết, làm méo mó ký hiệu Hy Lạp, vẽ sai chiều mũi tên và tạo ra văn bản vô nghĩa (gibberish).
   * Bắt buộc phải rà soát thủ công 100% từng chi tiết trên ảnh do AI sinh ra trước khi đưa vào tài liệu chính thức. Nếu chữ bị lỗi, phải tái tạo lại sơ đồ bằng mã nguồn (SVG, Matplotlib, TikZ) hoặc chỉnh sửa đồ họa chuyên nghiệp.

### 13.6. Quy trình 5 bước kiểm soát chất lượng sơ đồ bắt buộc (Mandatory 5-Step QA Workflow)

Mỗi khi tạo mới hoặc hiệu chỉnh bất kỳ sơ đồ khoa học nào, AI bắt buộc thực hiện tuần tự 5 bước:

1. **Bước 1 — Quy hoạch bố cục không gian (Spatial Planning):**
   * Định vị vùng trung tâm cho đối tượng hình học cốt lõi (ví dụ: airfoil profile, moay-ơ, cánh chân vịt).
   * Phân bổ trước các "hành lang trống" xung quanh để chứa các vector, nhãn ký hiệu và công thức.
2. **Bước 2 — Dựng hình sơ bộ và định vị thành phần (Component Assembly):**
   * Vẽ hình học cơ sở, các trục tọa độ, đường tham chiếu.
   * Vẽ các vector vật lý theo đúng độ lớn tương đối và góc nghiêng chuẩn xác.
   * Đặt các nhãn đại lượng và công thức vào các hành lang đã quy hoạch.
3. **Bước 3 — Quét va chạm toàn diện (Full Collision Scan):**
   Thực hiện rà soát nghiêm ngặt 6 kịch bản va chạm:
   * [ ] *Va chạm Chữ - Chữ:* Có bất kỳ chữ, nhãn, số mũ, chỉ số dưới nào đè lên nhau không?
   * [ ] *Va chạm Chữ - Đường:* Có công thức hoặc nhãn nào bị đường cong, mũi tên, trục dóng chạy xuyên qua không?
   * [ ] *Va chạm Đầu mũi tên:* Nhãn vector có che mất đầu mũi tên hoặc điểm đặt lực không?
   * [ ] *Va chạm Biên (Clipping):* Có ký hiệu hay công thức nào tràn ra ngoài mép khung hình bị cắt cụt không?
   * [ ] *Chéo đường chú thích:* Các đường dóng chỉ thị có cắt chéo nhau gây nhầm lẫn không?
   * [ ] *Khả năng đọc thực tế:* Kích thước chữ có đọc rõ được ở tỷ lệ hiển thị 100% trong tài liệu không?
4. **Bước 4 — Hiệu chỉnh và Tối ưu hóa (Active Remediation):**
   * Di dời các nhãn có nguy cơ va chạm sang vùng trống an toàn hơn.
   * Tăng kích thước canvas nếu không gian quá chật hẹp.
   * Ngắt dòng các công thức dài hoặc đưa vào khung ghi chú phụ trợ bên ngoài.
   * Thêm nền đệm mờ (background halo/box) khi cần thiết.
5. **Bước 5 — Xuất bản và Kiểm định thị giác trên tệp đầu ra cuối cùng (Visual Verification on Final Output):**
   * Xuất tệp đồ họa chính thức (PNG, PDF, SVG).
   * **Nguyên tắc bất biến:** Không bao giờ suy đoán rằng "code sửa rồi thì hình đã đẹp". AI bắt buộc phải mở/kiểm tra trực quan tệp hình ảnh xuất ra thực tế (hoặc render kiểm chứng) để xác nhận 100% không còn bất kỳ điểm va chạm nào.

### 13.7. Tiêu chí nghiệm thu chất lượng sơ đồ (Acceptance Criteria)

Một sơ đồ khoa học chỉ được xem là đạt chuẩn nghiệm thu khi thỏa mãn trọn vẹn 7 tiêu chí:
* **TIÊU CHÍ 1 — ZERO OVERLAP:** 100% văn bản, nhãn, ký hiệu, công thức hoàn toàn tách bạch, không một điểm chạm đè ngoài ý muốn.
* **TIÊU CHÍ 2 — ZERO CLIPPING:** Không có bất kỳ thành phần nào bị cắt xén ở các mép viền của hình ảnh.
* **TIÊU CHÍ 3 — UNAMBIGUOUS ASSOCIATION:** Mọi nhãn, đại lượng và góc đều liên kết rõ ràng, không thể gây nhầm lẫn với đối tượng hình học mà nó biểu diễn.
* **TIÊU CHÍ 4 — SCIENTIFIC FIDELITY:** Ý nghĩa vật lý, hướng vector, góc độ và công thức toán học được bảo tồn nguyên vẹn 100%.
* **TIÊU CHÍ 5 — NATIVE RESOLUTION READABILITY:** Đọc rõ ràng toàn bộ nội dung ở kích thước hiển thị thực tế trong báo cáo/tài liệu mà không cần phải zoom phóng to quá mức.
* **TIÊU CHÍ 6 — EVIDENCE-BASED QA:** Đã được kiểm tra trực quan trên tệp kết quả cuối cùng trước khi báo cáo hoàn tất.
* **TIÊU CHÍ 7 — NO BURNED-IN FIGURE TITLES (Tuyệt đối không nhúng tiêu đề hình ảnh vào canvas):**
  * Tuyệt đối không nhúng (burn-in) tiêu đề hình ảnh (ví dụ: `Figure X: Title...`, `Hình X: Tiêu đề...`) trực tiếp vào bên trong canvas đồ họa hoặc file ảnh xuất ra (`.png`, `.jpg`).
  * Toàn bộ tiêu đề/chú thích hình ảnh phải được để trống trên canvas ảnh và được định dạng bằng văn bản trong tài liệu chính (Word/LaTeX/Markdown) đặt bên dưới hình ảnh.
  * *Lý do chuẩn hóa quốc tế:* Giữ đúng chuẩn xuất bản tạp chí/kỷ yếu khoa học (IEEE, Elsevier, Springer, SNAME, ITTC), cho phép công cụ dàn trang tự động đánh số thứ tự hình (`Figure \ref{...}` hoặc Caption Numbering), tối ưu tỷ lệ hiển thị canvas và hoàn toàn tương thích với layout tài liệu 2 cột.

### 13.8. Phạm vi áp dụng và Trách nhiệm thực thi

* Quy chuẩn này có hiệu lực bắt buộc đối với tất cả các Agent, subagent và các phiên làm việc trong dự án PROPCON khi tạo, biên tập hoặc xuất bản:
  * Các báo cáo nghiên cứu thuật toán tại `Document/AlgorithmResearch/`.
  * Các tài liệu kiến trúc hệ thống tại `Document/ArchitectureDesign/`.
  * Các báo cáo kỹ thuật thủy động học, cơ khí tại `Document/MechanicalReports/`.
  * Dữ liệu minh họa nghiên cứu tại `Document/IllustrativeData/` và hình ảnh kết quả tại `Result/IMAGE/`.
  * Mọi sơ đồ nhúng trong tài liệu DOCX, PDF, HTML, Markdown hoặc slide thuyết trình.
* Khi phát hiện sơ đồ cũ tồn tại lỗi va chạm trong quá trình bảo trì hoặc nâng cấp tài liệu, Agent có trách nhiệm báo cáo và tiến hành chuẩn hóa lại sơ đồ theo đúng quy chuẩn tại Mục 13 này.


## 14. QUY CHẾ QUẢN TRỊ TRÍ NHỚ VÀ PHỤC HỒI NGỮ CẢNH DÀI HẠN (PROPCON MEMORY GOVERNANCE PROTOCOL)

### 14.1. Nguyên tắc cốt lõi: Bắt buộc thực thi theo cơ chế Memory-First (Mandatory Memory-First Execution)
Mọi AI Agent, subagent hoặc phiên làm việc trong dự án PROPCON bắt buộc phải tuân thủ nghiêm ngặt quy trình Memory-First. Tuyệt đối không được phép tiến hành lập kế hoạch, chỉnh sửa mã nguồn hoặc thực thi câu lệnh làm thay đổi trạng thái dự án khi chưa hoàn thành bước đồng bộ và truy xuất trí nhớ lịch sử.

### 14.2. Quy trình bắt buộc trước khi bắt đầu tác vụ (Pre-Task Context & Memory Retrieval)
Trước khi phân tích, sửa code hoặc đưa ra đề xuất kỹ thuật, Agent phải tuần tự thực hiện:
1. **Xác định dự án và định danh phiên:** Xác định đúng workspace `PROPCON`, project `PROPCON2.5`, session ID và conversation ID thực tế.
2. **Đọc tài liệu chỉ đạo:** Đọc `AGENTS.md`, `GEMINI.md` và kiểm tra trạng thái Git repository (`git status`).
3. **Nạp trạng thái phiên gần nhất:** Đọc `SESSION_STATE.md` và `HANDOFF.md` để nắm bắt mục tiêu đang dở dang và các bàn giao từ phiên trước.
4. **Truy xuất trí nhớ bền vững (Persistent Memory Query):**
   * Sử dụng công cụ MCP `memory_query` (hoặc CLI `ai-memory search`) để tìm kiếm thông tin lịch sử liên quan đến tác vụ hiện tại.
   * Truy xuất Decision Log (`docs/decisions/`) để xác định các quyết định kỹ thuật đã phê duyệt (`APPROVED`), các đề xuất đã bị bác bỏ (`REJECTED`) và quyết định thay thế (`SUPERSEDED`).
5. **Kiểm tra tiền lệ và bài học thất bại:** Tra cứu các lần thử nghiệm trước đó liên quan đến module/vấn đề đang xử lý, xác định nguyên nhân thất bại để không lặp lại sai lầm cũ.
6. **Báo cáo ngữ cảnh tóm tắt (Context Summary):** Xuất bản bản tóm tắt ngắn gọn trước khi bắt tay thực hiện gồm: Nhiệm vụ hiện tại, Các quyết định lịch sử liên quan, Trạng thái module thực tế, Ràng buộc kỹ thuật áp dụng và Hướng xử lý dự kiến.
7. **Xử lý khi không tìm thấy dữ liệu:** Nếu truy xuất bộ nhớ không có kết quả, tuyệt đối không vội kết luận rằng "thông tin chưa từng tồn tại". Bắt buộc kiểm tra lại `PROGRESS.md`, tài liệu chính thức trong `Document/` và Git history trước khi kết luận thiếu thông tin.

### 14.3. Định danh và truy vết bản ghi tác vụ (Memory Record Traceability & Identification)
Mọi bản ghi bộ nhớ tác vụ bền vững phải bảo đảm tính toàn vẹn và có cấu trúc truy vết:
- **Định danh chính xác (Identification):** Ghi rõ `Task ID`, `Memory ID` (nếu có), `Project` (`PROPCON2.5`), `Session ID` và `Conversation ID` thực tế từ hệ thống. **TUYỆT ĐỐI CẤM TỰ BỊA ĐẶT (FABRICATE) SESSION ID HAY CONVERSATION ID**. Nếu không lấy được ID, ghi rõ `UNAVAILABLE` kèm lý do kỹ thuật.
- **Mô tả tác vụ (Task Description):** Tiêu đề, mục tiêu gốc, yêu cầu người dùng, phạm vi và các giới hạn loại trừ.
- **Tham chiếu kế hoạch (Plan References):** Đường dẫn tương đối chuẩn trong repo (ví dụ: `docs/research/...`, `Document/MechanicalReports/...`).
- **Lịch sử thực thi (Execution History):** Mốc thời gian bắt đầu/kết thúc, danh sách file tạo mới/chỉnh sửa/xóa bỏ, kịch bản test đã chạy và Git commit hash.
- **Trạng thái chuẩn hóa (Controlled Status):** `PLANNED`, `IN_PROGRESS`, `PARTIALLY_COMPLETED`, `BLOCKED`, `COMPLETED`, `FAILED`, `ABANDONED`, `SUPERSEDED`. Phân biệt rõ hoàn thành code với hoàn thành nghiệm thu toàn diện tác vụ (phải có validation thực tế mới được chuyển `COMPLETED`).
- **Nguồn chứng cứ (Evidence & Provenance):** Ghi rõ số liệu xuất phát từ test log thực tế, trích dẫn tài liệu hay phê duyệt trực tiếp của người dùng. Phân biệt rõ chỉ đạo của người dùng với suy luận của AI.

### 14.4. Duy trì trạng thái liên tục trong khi thực thi (In-Execution Checkpointing)
- Không chờ đến khi kết thúc phiên mới ghi nhận trạng thái.
- Khi đạt được một mốc quan trọng (tạo plan, sửa module cốt lõi, chạy test suite, phát hiện bug nghiêm trọng, nhận phê duyệt hoặc bác bỏ từ người dùng), Agent phải chủ động cập nhật trạng thái vào `TASK_STATE.md` và `SESSION_STATE.md`.
- Ghi lại các bước đã hoàn thành, bước đang thực hiện dở dang và bước tiếp theo để sẵn sàng phục hồi nếu phiên làm việc bị ngắt đột ngột (timeout, out-of-context, crash).

### 14.5. Đóng tác vụ và đồng bộ tri thức bền vững (Task Closure & Persistence Verification)
Trước khi tuyên bố đóng tác vụ:
1. Cập nhật hồ sơ tác vụ và `SESSION_STATE.md`.
2. Tạo bản thảo bàn giao `HANDOFF.md` cho phiên tiếp theo.
3. Nếu có quyết định kỹ thuật mới, lập tức cập nhật vào `docs/decisions/` và đồng bộ vào `ai-memory` qua `memory_write_page`.
4. Ghi nhận chính xác các file đã sửa đổi và bằng chứng kiểm thử thực tế.
5. **Xác minh ghi nhớ thành công (Verify Persistence):** Đọc lại bản ghi vừa tạo/cập nhật trong `ai-memory`. Nếu ghi thất bại, không được bỏ qua trong im lặng; phải kích hoạt cơ chế lưu dự phòng (fallback checkpoint) trực tiếp vào hệ thống tệp cục bộ (`docs/memory/`) và báo cáo rõ vị trí lưu trữ.

### 14.6. Kiểm soát tính toàn vẹn của quyết định kỹ thuật (Decision Integrity & Hierarchy)
1. **Quyết định `APPROVED`:** Là chân lý kỹ thuật ưu tiên cao nhất trong quá trình thiết kế, lập trình và xuất báo cáo.
2. **Quyết định `REJECTED`:** Tuyệt đối không bao giờ được đề xuất lại như một giải pháp mới nếu không có lý giải kỹ thuật đột phá và chưa được người dùng yêu cầu xem xét lại.
3. **Quyết định `SUPERSEDED`:** Bắt buộc phải dẫn chiếu tới quyết định mới thay thế nó.
4. **Kết quả thử nghiệm `EXPERIMENTAL`:** Chỉ được xem là giả thuyết phục vụ nghiên cứu, không được coi là kết luận chính thức của dự án.
5. **Xử lý xung đột:** Khi phát hiện hai quyết định `APPROVED` mâu thuẫn nhau, hoặc trí nhớ mâu thuẫn với tài liệu chuẩn trong `AGENTS.md` / `Document/`, Agent phải dừng lại, báo cáo rõ xung đột và xin chỉ đạo từ người dùng. Tuyệt đối không tự ý thay đổi quyết định kiến trúc khi chưa được phê duyệt.

### 14.7. Chống trùng lặp và ngăn chặn thông tin lỗi thời (Anti-Duplication & Hygiene)
- Duy trì định danh tác vụ ổn định (Stable Task IDs). Ưu tiên cập nhật bản ghi hiện có thay vì tạo bản ghi mới trùng lặp nội dung.
- Khi phạm vi công việc mở rộng hoặc thay đổi lớn, tạo tác vụ con liên kết (`child task`) hoặc phiên bản tác vụ mới có dẫn chiếu lịch sử; không âm thầm ghi đè làm mất vết lịch sử cũ.
- Bảo tồn toàn bộ các quyết định lịch sử để phục vụ kiểm toán (Audit Trail); không xóa quyết định cũ chỉ vì đã có quyết định thay thế.

### 14.8. Cơ chế thực thi và Công cụ hỗ trợ (Enforcement Mechanisms & Tooling)
Hệ thống trí nhớ được giám sát và thực thi qua 3 tầng bảo vệ:
1. **Tầng 1 (Tự động hóa Lifecycle Hooks):** `.agents/hooks.json` và `~/.gemini/config/hooks.json` tự động chụp các mốc `SessionStart` (nạp ngữ cảnh và handoff) và `Stop` (nhắc nhở checkpoint).
2. **Tầng 2 (Bộ công cụ MCP Server & Skills):** MCP Server `ai-memory` cung cấp các công cụ native (`memory_query`, `memory_write_page`, `memory_read_page`, `memory_handoff_begin`...) và Skill `/continue` kết nối đồng bộ.
3. **Tầng 3 (Quy chế kiểm soát AGENTS.md):** Mọi Agent có nghĩa vụ tự giác kiểm tra và tuân thủ các quy tắc trong Mục 14 này trong từng câu trả lời và hành động.
