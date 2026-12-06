"""Visual Slide Renderer: exports PPTX slides to high-res PNGs via PowerPoint Desktop COM and verifies pixel integrity."""
import argparse
import gc
import json
import os
import sys
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw


def _estimate_bg_rgb(img: Image.Image) -> Tuple[int, int, int]:
    w, h = img.size
    corners = [
        img.getpixel((0, 0)),
        img.getpixel((max(0, w - 1), 0)),
        img.getpixel((0, max(0, h - 1))),
        img.getpixel((max(0, w - 1), max(0, h - 1))),
    ]
    return Counter(corners).most_common(1)[0][0]


def verify_rendered_slides(
    png_paths: List[str],
    expected_count: int,
    expected_size: Tuple[int, int] = (1920, 1080),
    min_non_bg_ratio: float = 0.015,
) -> Dict[str, Any]:
    """Verify rendered PNG count, exact dimensions, readability, and non-blank visual content."""
    failures: List[str] = []
    slide_reports: List[Dict[str, Any]] = []

    if len(png_paths) != expected_count:
        failures.append(f"Expected {expected_count} rendered PNGs, got {len(png_paths)}")

    for idx, p in enumerate(png_paths, start=1):
        if not os.path.exists(p):
            failures.append(f"Slide {idx}: missing PNG at {p}")
            continue
        try:
            with Image.open(p) as raw:
                img = raw.convert("RGB")
                actual_size = img.size
                if actual_size != expected_size:
                    failures.append(f"Slide {idx}: size {actual_size} != expected {expected_size}")
                thumb = img.resize((320, 180))
                bg = _estimate_bg_rgb(thumb)
                pixels = list(thumb.getdata())
                non_bg = sum(
                    1
                    for r, g, b in pixels
                    if (abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2])) > 12
                )
                ratio = non_bg / max(1, len(pixels))
                if ratio < min_non_bg_ratio:
                    failures.append(
                        f"Slide {idx}: near-blank slide (non_bg_ratio={ratio:.4f} < {min_non_bg_ratio})"
                    )
                slide_reports.append(
                    {
                        "slide": idx,
                        "path": p,
                        "size": list(actual_size),
                        "bg_rgb": list(bg),
                        "non_bg_ratio": round(ratio, 4),
                    }
                )
        except Exception as exc:
            failures.append(f"Slide {idx}: failed to inspect PNG ({exc})")

    return {
        "verdict": "PASS" if not failures else "FAIL",
        "checked": len(png_paths),
        "expected": expected_count,
        "expected_size": list(expected_size),
        "slides": slide_reports,
        "failures": failures,
    }


def _build_contact_sheet(png_paths: List[str], out_path: str) -> Optional[str]:
    if not png_paths:
        return None
    cols = 3 if len(png_paths) >= 6 else min(2, len(png_paths))
    rows = (len(png_paths) + cols - 1) // cols
    thumb_w, thumb_h = 640, 360
    pad_x, pad_y = 24, 36
    header_h = 28

    sheet_w = pad_x + cols * (thumb_w + pad_x)
    sheet_h = pad_y + rows * (thumb_h + header_h + pad_y)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (244, 246, 250))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(png_paths):
        r = idx // cols
        c = idx % cols
        x0 = pad_x + c * (thumb_w + pad_x)
        y0 = pad_y + r * (thumb_h + header_h + pad_y)
        draw.text((x0 + 4, y0), f"Slide {idx + 1:02d}", fill=(15, 37, 55))
        with Image.open(p) as raw:
            thumb = raw.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0, y0 + header_h))
        draw.rectangle(
            [x0, y0 + header_h, x0 + thumb_w - 1, y0 + header_h + thumb_h - 1],
            outline=(180, 192, 208),
            width=2,
        )

    sheet.save(out_path, format="PNG")
    return out_path


def render_pptx_to_pngs(
    pptx_path: str,
    out_dir: str,
    width: int = 1920,
    height: int = 1080,
    create_contact_sheet: bool = True,
) -> Dict[str, Any]:
    """Render every slide of a PPTX file to PNG using an isolated PowerPoint Desktop COM instance."""
    abs_pptx = os.path.abspath(pptx_path)
    if not os.path.exists(abs_pptx):
        return {
            "status": "FILE_NOT_FOUND",
            "error": f"PPTX not found: {abs_pptx}",
            "slide_count": 0,
            "resolution": [width, height],
            "png_paths": [],
            "contact_sheet": None,
            "verification": {"verdict": "FAIL", "failures": ["Input PPTX missing"]},
        }

    abs_out = os.path.abspath(out_dir)
    os.makedirs(abs_out, exist_ok=True)

    try:
        import pythoncom
        import pywintypes
        import win32com.client
    except ImportError as exc:
        return {
            "status": "COM_UNAVAILABLE",
            "error": str(exc),
            "slide_count": 0,
            "resolution": [width, height],
            "png_paths": [],
            "contact_sheet": None,
            "verification": {"verdict": "FAIL", "failures": [f"COM library unavailable: {exc}"]},
        }

    png_paths: List[str] = []
    slide_count = 0
    app = None
    pres = None
    co_initialized = False

    try:
        pythoncom.CoInitialize()
        co_initialized = True
        app = win32com.client.DispatchEx("PowerPoint.Application")
        pres = app.Presentations.Open(abs_pptx, ReadOnly=True, Untitled=False, WithWindow=False)
        slide_count = int(pres.Slides.Count)
        for idx in range(1, slide_count + 1):
            slide = pres.Slides.Item(idx)
            png_path = os.path.join(abs_out, f"slide_{idx:02d}.png")
            slide.Export(png_path, "PNG", int(width), int(height))
            png_paths.append(png_path)
    except Exception as exc:
        return {
            "status": "COM_ERROR",
            "error": f"{type(exc).__name__}: {exc}",
            "slide_count": slide_count,
            "resolution": [width, height],
            "png_paths": png_paths,
            "contact_sheet": None,
            "verification": {"verdict": "FAIL", "failures": [f"PowerPoint COM error: {exc}"]},
        }
    finally:
        if pres is not None:
            try:
                pres.Close()
            except Exception:
                pass
            pres = None
        if app is not None:
            try:
                app.Quit()
            except Exception:
                pass
            app = None
        gc.collect()
        if co_initialized:
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass

    contact_sheet = None
    if create_contact_sheet and png_paths:
        contact_sheet = _build_contact_sheet(png_paths, os.path.join(abs_out, "contact_sheet.png"))

    verification = verify_rendered_slides(
        png_paths=png_paths,
        expected_count=slide_count,
        expected_size=(int(width), int(height)),
    )

    return {
        "status": "OK",
        "pptx": abs_pptx,
        "out_dir": abs_out,
        "slide_count": slide_count,
        "resolution": [int(width), int(height)],
        "png_paths": png_paths,
        "contact_sheet": contact_sheet,
        "verification": verification,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HPDS PowerPoint COM Visual Slide Renderer")
    parser.add_argument("pptx", help="Path to target .pptx presentation")
    parser.add_argument("--out", default="", help="Output directory for rendered PNGs")
    parser.add_argument("--width", type=int, default=1920, help="Export width in pixels (default: 1920)")
    parser.add_argument("--height", type=int, default=1080, help="Export height in pixels (default: 1080)")
    parser.add_argument("--no-contact-sheet", action="store_true", help="Skip generating contact_sheet.png")
    args = parser.parse_args()

    target_out = args.out or os.path.join(
        os.path.dirname(os.path.abspath(args.pptx)),
        f"{os.path.splitext(os.path.basename(args.pptx))[0]}_rendered",
    )
    report = render_pptx_to_pngs(
        args.pptx,
        target_out,
        width=args.width,
        height=args.height,
        create_contact_sheet=not args.no_contact_sheet,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    verdict = report.get("status") == "OK" and report.get("verification", {}).get("verdict") == "PASS"
    sys.exit(0 if verdict else 1)
