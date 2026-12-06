#!/usr/bin/env python3
"""
AutoCAD Accoreconsole Automation Runner
Drives AutoCAD's headless console (accoreconsole.exe) to:
1. Compile DXF drawings into native DWG format.
2. Headless plot DXF/DWG drawings to production PDF using DWG To PDF.pc3.
3. Run custom AutoLISP scripts in an isolated child process.
"""

import os
import sys
import tempfile
import subprocess
import argparse
from pathlib import Path

def find_accoreconsole() -> str:
    """Finds accoreconsole.exe via standard environment paths or registry."""
    override = os.environ.get("CAD_ACCORECONSOLE")
    if override and Path(override).is_file():
        return override

    candidates = [
        r"C:\Program Files\Autodesk\AutoCAD 2026\accoreconsole.exe",
        r"C:\Program Files\Autodesk\AutoCAD 2024\accoreconsole.exe",
    ]
    for c in candidates:
        if Path(c).is_file():
            return c

    # Search Program Files
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    found = list(Path(pf).glob("Autodesk/AutoCAD */accoreconsole.exe"))
    if found:
        return str(sorted(found, reverse=True)[0])

    raise FileNotFoundError("AutoCAD accoreconsole.exe not found on system.")

def convert_dxf_to_dwg(input_dxf: str, output_dwg: str, dwg_version: str = "2018", timeout: int = 60) -> bool:
    accore = find_accoreconsole()
    in_p = Path(input_dxf).resolve()
    out_p = Path(output_dwg).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_p = Path(tmpdir)
        scr_file = tmp_p / "convert.scr"

        # AutoCAD script syntax: forward slashes required
        out_str = str(out_p).replace("\\", "/")
        scr_content = f"""(vl-load-com)
(setvar "FILEDIA" 0)
(setvar "CMDDIA" 0)
(setvar "SECURELOAD" 0)
(command "_.ZOOM" "_E")
(command "_.SAVEAS" "{dwg_version}" "{out_str}")
(command "_.QUIT")
"""
        scr_file.write_text(scr_content, encoding="utf-8")

        cmd = [
            accore,
            "/i", str(in_p),
            "/s", str(scr_file)
        ]

        print(f"Executing: accoreconsole /i {in_p.name} -> {out_p.name}")
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
        if out_p.is_file() and out_p.stat().st_size > 0:
            print(f"Successfully generated native DWG: {out_p} ({out_p.stat().st_size} bytes)")
            return True
        else:
            print("Conversion failed. Console output:", file=sys.stderr)
            print(proc.stdout.decode("utf-16-le", errors="replace"), file=sys.stderr)
            return False

def plot_to_pdf(input_file: str, output_pdf: str, paper_size: str = "ISO A2 (420.00 x 594.00 MM)", timeout: int = 90) -> bool:
    accore = find_accoreconsole()
    in_p = Path(input_file).resolve()
    out_p = Path(output_pdf).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_p = Path(tmpdir)
        scr_file = tmp_p / "plot.scr"
        out_str = str(out_p).replace("\\", "/")

        scr_content = f"""(vl-load-com)
(setvar "FILEDIA" 0)
(setvar "CMDDIA" 0)
(setvar "SECURELOAD" 0)
(command "-PLOT" "Y" "" "DWG To PDF.pc3" "{paper_size}" "M" "L" "N" "E" "F" "C" "Y" "monochrome.ctb" "Y" "N" "{out_str}" "Y" "Y")
(command "_.QUIT")
"""
        scr_file.write_text(scr_content, encoding="utf-8")

        cmd = [accore, "/i", str(in_p), "/s", str(scr_file)]
        print(f"Plotting to PDF: {in_p.name} -> {out_p.name}")
        subprocess.run(cmd, capture_output=True, timeout=timeout)
        if out_p.is_file() and out_p.stat().st_size > 0:
            print(f"Successfully plotted PDF: {out_p} ({out_p.stat().st_size} bytes)")
            return True
        else:
            print(f"Plot failed or empty PDF produced.", file=sys.stderr)
            return False

def main():
    parser = argparse.ArgumentParser(description="AutoCAD Headless Automation Runner")
    parser.add_argument("--input", "-i", required=True, help="Input DXF or DWG path")
    parser.add_argument("--output-dwg", help="Output DWG file path")
    parser.add_argument("--plot-pdf", help="Output PDF file path")
    args = parser.parse_args()

    try:
        acc = find_accoreconsole()
        print(f"Using AutoCAD Core Engine: {acc}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    success = True
    if args.output_dwg:
        success = convert_dxf_to_dwg(args.input, args.output_dwg)
    if args.plot_pdf and success:
        target_in = args.output_dwg if args.output_dwg else args.input
        success = plot_to_pdf(target_in, args.plot_pdf)

    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
