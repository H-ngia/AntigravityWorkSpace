# 01. HPDS Architecture (Hybrid Presentation Design System)

## 1. Kiến trúc tổng thể 2 tầng độc lập
- **PPT Engine Layer (`~/.gemini/config/skills/ppt-master` v6.10.0):** Giữ nguyên bản gốc không chỉnh sửa (`attribution_guard.py` exit 0), phụ trách biên dịch SVG sang DrawingML (`svg_to_pptx.py`) và kiểm toán SVG (`svg_quality_checker.py`).
- **HPDS Design Intelligence Layer (`~/.gemini/config/skills/pptx-hpds` & `/pptx-*`):**
  1. `DesignAnalyzer`: Phân tích chủ đề, mục đích, đối tượng, domain, độ phức tạp kỹ thuật.
  2. `StyleIntelligence`: Đề xuất Auto hoặc 3 phương án Suggest khác biệt thực sự về family, bảng màu, typography và texture.
  3. `VisualLibrary`: Nối kết style với 15 palettes, 7 typography systems và 6 vector texture groups.
  4. `LayoutIntelligence`: Phân bổ 28 layout archetypes chống lặp lại liên tiếp.
  5. `DomainPackManager`: 8 gói chuyên ngành (đặc biệt Marine Engineering / PROPCON BEMT-CFD & Aerospace).
  6. `DesignAuditor` & Validators: Kiểm toán Design Alignment và Strict Native Editability qua OpenXML.
