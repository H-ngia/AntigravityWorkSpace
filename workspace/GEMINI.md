# PROPCON 2.5 — SYSTEM IDENTITY & CANONICAL PROJECT CONTEXT

## 1. Project Identity
- **Project Name:** PROPCON 2.5 (Propeller Design & CFD Hydrodynamic Automation System)
- **Active Workspace Policy (MANDATORY):** Mọi tương tác, chỉnh sửa mã nguồn và chạy thử nghiệm **chỉ thực hiện trên `g:\My Drive\PROPCON2.5` (`PROPCON 2.5`)**. Tuyệt đối **không chỉnh sửa `g:\My Drive\PROPCON2.2`** (đã đóng băng làm bản lưu trữ).
- **Primary Domain:** Naval Architecture, Marine Propeller Hydrodynamics (BEMT & Wageningen B-Series), CFD Surface Preparation & Automated Meshing (ANSYS Fluent / SpaceClaim).
- **Core Principle:** **PRESERVE FIRST, UPGRADE ONLY, ASK BEFORE CHANGING** (Strict Architecture Preservation Policy defined in `AGENTS.md`).
- **Benchmark Specifications:**
  - Diameter $D = 600\text{ mm}$ ($R = 300\text{ mm}$), Hub diameter $D_{\text{hub}} = 90\text{ mm}$, Hub height $H_{\text{hub}} = 100.4\text{ mm}$, Shaft bore $d_{\text{shaft}} = 31.5\text{ mm}$.
  - Blades $B = 3$, Radial sections $N = 25$, Design Thrust $T = 1075.0\text{ N}$ at $V_\infty = 1.0\text{ m/s}$, $300\text{ RPM}$, Seawater density $\rho = 1025\text{ kg/m}^3$.
  - Airfoil Section: `naca66.dat`, Mid-chord alignment $0.50c$.

---

## 2. Three-Layer Memory & Context Architecture
PROPCON employs an automated three-layer memory model to ensure zero amnesia across sessions and agents:

1. **Layer 1 — Canonical Project Context (Ground Truth in Git):**
   - `AGENTS.md`: Supreme behavioral constitution, coding constraints, document formatting, and Memory Governance (Section 14).
   - `PROGRESS.md`: Chronological project log, benchmark history, and completed engineering milestones.
   - `docs/architecture/`: System diagrams, module flowcharts, and architecture specifications.
   - `docs/decisions/`: Architecture Decision Records (ADR) tracking `APPROVED`, `REJECTED`, `SUPERSEDED`, and `EXPERIMENTAL` technical decisions.
   - `docs/memory/`: Canonical durable project knowledge, known bugs, gotchas, and guidelines.
   - `docs/development/`: System reports, testing protocols, and implementation plans.

2. **Layer 2 — Persistent Memory Engine (ai-memory):**
   - Native Rust engine with SQLite FTS5 search and Git-backed Markdown wiki.
   - Integration: Managed via MCP Server (`ai-memory`) exposing `memory_query`, `memory_write_page`, `memory_read_page`, `memory_handoff_begin`, etc.
   - Project Coordinate: `workspace = "PROPCON"`, `project = "PROPCON2.5"` (configured in `.ai-memory.toml`).

3. **Layer 3 — Active Session State:**
   - `SESSION_STATE.md`: Real-time state of the active session (current goal, active module, modified files, test execution, blockers, risks, next action).
   - `HANDOFF.md`: Seamless baton handoff for cross-session continuity.
   - `TASK_STATE.md`: In-flight task execution trace with real non-fabricated identifiers.

---

## 3. Module Hierarchy & Responsibilities
- `main.py`: Interactive CLI entry point and orchestration launcher.
- `pipeline.py`: End-to-end design pipeline coordinator (BEMT $\to$ Geometry $\to$ CAD $\to$ Export $\to$ Meshing).
- `bemt/`: Blade Element Momentum Theory solver, cavitation margin check, and `RPMPerformanceEstimator`.
- `geometry/`: Section distribution, pitch/rake/skew calculations, spline interpolation, and 3D lofting surfaces.
- `cad/`: OpenCASCADE / Solid CAD solid modeling, hub generation, blade-hub boolean union, root fillets, STEP/IGES export.
- `mesh/`: ANSYS Fluent Meshing journal generator, batch meshing scripts, and Boost Mode CPU allocator.
- `viewer/`: Unified 3D visualization workbench (Vedo / VTK).
- `session/`: User inputs, configuration state logging, and session recording.
- `Document/`: Publication-grade technical reports, graduation thesis sections, and verified research documents (strictly governed by `Document/common_docx_formatter.py`).

---

## 4. Mandatory Memory-First Protocol (Quick Reference)
1. **At Session Start:** Read `SESSION_STATE.md` and `HANDOFF.md`. Run `memory_query` to retrieve relevant technical history and check the Decision Log (`docs/decisions/`).
2. **During Task:** Record checkpoints in `TASK_STATE.md` whenever key milestones or blockers occur.
3. **At Task End:** Update `SESSION_STATE.md`, `HANDOFF.md`, and write durable decisions to `docs/decisions/` and `ai-memory`.
4. **Never Fabricate IDs:** Use actual system conversation/session IDs or `UNAVAILABLE`.
5. **Honor Decision Status:** Never revive a `REJECTED` decision without explicit user approval.
6. **No Burned-in Figure Titles:** Never embed figure numbers/titles (`Figure X: ...`) inside graphic canvases; reserve all titles for document text captions (AGENTS.md Section 13.7 Criterion 7).
