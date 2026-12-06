# 02. Installation Guide

## 1. Vị trí cài đặt Global Skills
- Upstream PPT Master: `C:\Users\PC\.gemini\config\skills\ppt-master`
- HPDS Mother Skill: `C:\Users\PC\.gemini\config\skills\pptx-hpds`
- Bộ 6 Child Skills: `pptx-align`, `pptx-style`, `pptx-layout`, `pptx-engineering`, `pptx-build`, `pptx-audit` trong `C:\Users\PC\.gemini\config\skills\`.

## 2. Thư viện Python phụ thuộc
Đã cài đặt trong Python 3.13:
- `python-pptx >= 1.0.2`
- `XlsxWriter >= 3.3.4`
- `PyYAML >= 6.0`
- `lxml`
- `Pillow`

## 3. Kiểm tra cài đặt
```powershell
python "C:\Users\PC\.gemini\config\skills\ppt-master\scripts\attribution_guard.py"
python "C:\Users\PC\.gemini\config\skills\pptx-hpds\tests\test_hpds_suite.py"
```
