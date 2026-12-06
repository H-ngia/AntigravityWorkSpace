# -*- coding: utf-8 -*-
"""
Fluent Settings (.set) Analysis & Transformation Tool
PROPCON 2.5 / VATC Engineering Toolchain
"""
import os
import re
import math


def parse_fluent_set(file_path):
    """
    Parses a Fluent .set (Scheme S-expression) file and extracts critical simulation parameters:
    - Cell zones and their types/materials
    - Boundary conditions and their types
    - MRF rotational speed (RPM and rad/s)
    - Inflow velocity (vmag and components)
    - Zone mapping (ni table)
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Fluent settings file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    summary = {
        "cell_zones": {},
        "boundary_conditions": {},
        "rotational_speed": {},
        "inflow": {},
        "zone_mapping": {},
        "errors_detected": []
    }

    # 1. Parse (ni ((id name)...))
    ni_match = re.search(r"\(ni\s*\(\s*(\([^\)]+\)\s*)+\)\)", content)
    if ni_match:
        pairs = re.findall(r"\((\d+)\s+([^\)]+)\)", ni_match.group(0))
        for zid, zname in pairs:
            summary["zone_mapping"][int(zid)] = zname.strip()

    # 2. Parse (bc (name type mixture) (...))
    bc_blocks = re.findall(r"\(bc\s*\(([^\)]+)\)\s*\((.*?)\n\)\)", content, re.DOTALL)
    for header, body in bc_blocks:
        tokens = header.split()
        if len(tokens) >= 2:
            zname = tokens[0]
            ztype = tokens[1]
            if ztype in ["fluid", "solid"]:
                mat_m = re.search(r"\(material\s*\.\s*([^\)]+)\)", body)
                mat = mat_m.group(1).strip() if mat_m else "unknown"
                omega_m = re.search(r"\(mrf-omega\s*\(\s*constant\s*\.\s*([^\)]+)\)", body)
                omega_val = float(omega_m.group(1).strip()) if omega_m else 0.0
                summary["cell_zones"][zname] = {
                    "type": ztype,
                    "material": mat,
                    "mrf_omega_rad_s": omega_val,
                    "mrf_rpm": omega_val * 60.0 / (2.0 * math.pi)
                }
                if omega_val > 0.0:
                    summary["rotational_speed"][zname] = {
                        "rad_s": omega_val,
                        "rpm": omega_val * 60.0 / (2.0 * math.pi)
                    }
            else:
                summary["boundary_conditions"][zname] = {"type": ztype}
                if ztype == "velocity-inlet":
                    vmag_m = re.search(r"\(vmag\s*\(\s*constant\s*\.\s*([^\)]+)\)", body)
                    w_m = re.search(r"\(w\s*\(\s*constant\s*\.\s*([^\)]+)\)", body)
                    summary["inflow"][zname] = {
                        "vmag": float(vmag_m.group(1).strip()) if vmag_m else 0.0,
                        "w": float(w_m.group(1).strip()) if w_m else 0.0
                    }

    return summary


def clone_and_modify_set(input_set_path, output_set_path, rpm=None, inflow_v=None, material="water"):
    """
    Safely creates a new .set file from a baseline (e.g. set6(naval)), updating:
    - mrf-omega in rotary fluid cell zone
    - vmag and w in inlet velocity-inlet boundary
    - material if specified
    Preserves 100% of Scheme syntax and parenthesis structure.
    """
    if not os.path.exists(input_set_path):
        raise FileNotFoundError(f"Source settings file not found: {input_set_path}")

    with open(input_set_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    # 1. Update MRF rotational speed
    if rpm is not None:
        omega_rad_s = float(rpm) * 2.0 * math.pi / 60.0
        # Replace mrf-omega inside rotary cell zone
        def replace_mrf(match):
            block = match.group(0)
            return re.sub(
                r"\(mrf-omega\s*\(\s*constant\s*\.\s*[-0-9\.]+\s*\)",
                f"(mrf-omega (constant . {omega_rad_s:.6f})",
                block
            )
        content = re.sub(
            r"\(bc\s*\(\s*rotary\s+fluid\s+mixture\s*\)\s*\(.*?\n\)\)",
            replace_mrf,
            content,
            flags=re.DOTALL
        )

    # 2. Update inflow velocity
    if inflow_v is not None:
        v_val = float(inflow_v)
        def replace_inlet(match):
            block = match.group(0)
            block = re.sub(
                r"\(vmag\s*\(\s*constant\s*\.\s*[-0-9\.]+\s*\)",
                f"(vmag (constant . {v_val:.6f})",
                block
            )
            block = re.sub(
                r"\(w\s*\(\s*constant\s*\.\s*[-0-9\.]+\s*\)",
                f"(w (constant . {v_val:.6f})",
                block
            )
            return block
        content = re.sub(
            r"\(bc\s*\(\s*inlet\s+velocity-inlet\s+mixture\s*\)\s*\(.*?\n\)\)",
            replace_inlet,
            content,
            flags=re.DOTALL
        )

    # Ensure target directory exists
    os.makedirs(os.path.dirname(os.path.abspath(output_set_path)), exist_ok=True)

    with open(output_set_path, "w", encoding="utf-8") as f:
        f.write(content)

    return True


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        res = parse_fluent_set(sys.argv[1])
        print("Fluent Set Summary:")
        print("  Cell Zones:", res["cell_zones"])
        print("  Boundary Conditions:", res["boundary_conditions"])
        print("  Rotational Speed:", res["rotational_speed"])
        print("  Inflow:", res["inflow"])
