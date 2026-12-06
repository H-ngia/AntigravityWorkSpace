---
name: cad-drawing-to-model
description: Use when converting a 2D engineering drawing (multi-view DWG/DXF/image, orthographic views) into a 3D solid model with build123d or CadQuery — where no Python model exists yet, rebuild the part from the drawing. Also use when modifying an existing build123d/CadQuery Python model (change a dimension, move a hole, add a part; adjust a rack/frame/member assembly) through its source rather than re-reading the drawing.
version: 0.1.0
---

# CAD Drawing → 3D Model (build123d)

## First, Decide: Reconstruct or Modify?

This skill has two workflows. One question decides which one you are on:

> **Does a build123d/CadQuery Python model of this part already exist?**

| You have | Your goal | Path |
|---|---|---|
| 2D drawing (DWG/DXF/PNG), no Python model | 3D model / STEP / STL | **Part A** · Reconstruct |
| 2D drawing, no Python model | change something on the model | **Part A → Part B** (reconstruct, then modify) |
| STEP/STL only, no Python model | get a model / change something | **Part A → Part B** (re-parameterize from the geometry with user confirmation, then modify) |
| Existing build123d/CadQuery model | change a dimension, move a hole, add a part | **Part B** · Modify |

```mermaid
flowchart TD
    Start[Task] --> Fork{Task type?}
    Fork -- drawing to model --> A[Part A · Reconstruct]
    Fork -- modify, has Python model --> B[Part B · Modify]
    Fork -- modify, no Python model --> A
    Fork -- STEP/STL only, no model --> A
    A --> Again{Also need changes?}
    Again -- yes --> B
    Again -- no --> DA[Deliver model + drawing]
    B --> DB[Deliver changed model + change summary]
```

## Overview

An engineering drawing is a **specification, not a picture**. The failure mode is
never "can't constrain geometry" — it's **misinterpreting the views and guessing
parameters**.

- **Core principle:** resolve the drawing to a member-level spec (views → envelope →
  BOM → placement) **BEFORE writing model code**. Then every step is a checkable
  artifact.
- **Read the drawing as an IMAGE, never by parsing the DXF/DWG.** The drawing was
  authored for a human to read visually. Programmatic extraction of geometry,
  dimension text, layers, blocks, or units is full of traps: mojibake on Chinese
  labels (`Ø`/`µ`, `槽钢`), dimension-text ↔ entity association,
  hidden-vs-visible resolution, units. A single mis-read value silently corrupts the
  part. **Render the drawing to a PNG and READ IT VISUALLY** — `tools/render_dxf.py`
  handles DXF; for a real DWG, convert to DXF first with a third-party converter
  (e.g. `dwg2dxf` from LibreDWG/ODA), since DWG-to-image renders are unreliable for
  text. Then crop, rotate, zoom, and compare side-by-side.
  Afterwards use `tools/dump_dims.py` to cross-check the numbers you read — it is a
  checksum, not a substitute for reading.
- **Verify by rendering and comparing, not by computation.** Don't spend effort
  computing/proving a member "is correct" — render the view and visually compare it
  against the reference (the original drawing, or a before/after pair). A render that
  matches the reference IS the confirmation. Prefer an in-memory `Part` projection
  (`tools/render_part.py`) or a drawing DXF — **not STL** (coarse mesh, slow;
  export+import timed out at 120s). Save STL for a watertight check or an explicit
  mesh deliverable.
- **Verify with the user, not with yourself.** The user knows what the model should
  look like — you don't. Don't burn effort on internal doubt loops (re-checking the
  same value, re-rendering "just in case", computing proofs to convince yourself).
  Read once, model it, put the result in front of the user: their "yes" is the
  confirmation, their correction is the feedback.
- **Red line:** if you are unsure about any interpretation — a view, a dimension, a
  member's position/count/orientation — **ASK. Never guess.** Re-reading is cheap;
  rebuilding a wrong model is expensive. The user knows their drawing.

## Hard Requirement · Multimodal Vision

This skill is built on **reading drawings as images**, which requires a multimodal
model that can see images directly in context. Seeing a picture only through another
tool's text description does **not** count: a compressed description of a dimensioned
drawing loses exactly the numbers and layout the whole task depends on.

- **Reconstruction (drawing → model): refuse outright if you are not multimodal.**
  No direct vision → do not attempt. Refuse the task up front and explain why, rather
  than producing a plausible-but-wrong model from a text summary.
- **Modification with an existing Python model: try, but terminate on any vision
  need.** Working on the user's code (find parameter → change → re-run) is fine. The
  moment a step requires reading an image — rendering the drawing, a before/after
  comparison, a labeled member render — stop, tell the user you cannot see images,
  and end the task there. Do not substitute a text description of the image and
  continue.

## Environment · Setup & Dependency Check (versions optional)

This skill runs on a Python environment. **Set it up once per project in an
isolated virtualenv — never install into the system Python.** Prefer `uv` (fast,
reproducible); stdlib `venv` works the same. The `.venv/` lives at the project root
(keep it out of version control) — each model project gets its own env, matching the
"model as a reusable asset" layout. Versions are not critical; any recent release
works.

**Setup (preferred: uv):**

```bash
uv venv .venv                                   # project-local .venv/
uv pip install build123d pillow ezdxf matplotlib
source .venv/bin/activate
```

**Fallback (stdlib venv):**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install build123d pillow ezdxf matplotlib
```

The first install pulls large binary wheels (OCCT, the geometry kernel behind
build123d) — it is normal for this to take a minute.

| Package | Role |
|---|---|
| **build123d** | Parametric modeling (`Part`, `extrude`, booleans) **and** projection/rendering of the model views — no separate renderer needed |
| **pillow** | Reading, cropping, rotating, side-by-side / overlay comparison composites of drawing images |
| **ezdxf** | Reading a DXF and **rendering DXF → PNG** (`render_dxf` in `build123d-reference.md`) |
| **matplotlib** | Headless drawing backend used by `render_dxf` and the edge-line `project_views` |

**Run this before starting any task (all four must import cleanly):**

```bash
python -c "import build123d, PIL, ezdxf, matplotlib; print('deps OK')"
```

If any import fails, install the missing one **into the venv** first — the whole
skill depends on them. Confirm the render pipeline separately with a tiny model
before relying on it.

## Part A · Reconstruct: Drawing → Python Model

**When to use:** you supply a 2D drawing and want a 3D model / STEP / STL —
multi-view engineering drawing with dimension callouts, reconstructing a welded
frame, rack, cabinet, or member assembly.

Complex drawings are read **step-by-step, not in one shot** — even a human takes a
long time on a dense multi-view sheet; don't expect a one-round answer. Expect a
guided multi-turn flow: model one piece, show a render, the user confirms or
corrects, then proceed. The workflow below has built-in review checkpoints for
exactly this. If a task looks too big for one pass, break it into parts.

**Never parse the file for data** — DWG is closed binary and DXF entities don't
read back reliably (see Overview). We build the way a person reads a drawing:
render → read views/dimensions visually → rebuild in Python.

### Workflow

1. **Establish view mapping (FIRST, never skip).** For each view decide which face
   (front/back/left/right/top/bottom), which is long vs short edge, which is a
   section/detail. `侧视图(长边)` = side view on the long edge, `顶视图` = top,
   `底视图` = bottom. **Unresolved → STOP and ask.** See
   [reading-drawings.md](reading-drawings.md) §1-2.

2. **Read overall envelope** (L×W×H) from outermost dims; assign to X/Y/Z.

3. **Build a member BOM** from leader callouts: cross-section, quantity, length. See
   [reading-drawings.md](reading-drawings.md).

4. **Model every BOM line item first (each component in its own file).** Start with
   each member's own build function, **parameterized** (length, width, thickness as
   arguments — e.g. `channel(length, 80, 40, 5)`), so any dimension can be changed
   later without rewriting geometry. One component = one file. Render each in
   isolation and **show/ask the user to review the BOM parts before proceeding** —
   confirm profile, orientation, and dimensions. Wait for sign-off.

5. **Fix coordinate convention** (origin, Z-up); place with `Pos * Rot * part`.

6. **After user review, assemble — position + orientation (X/Y/Z) + quantity** for
   every member, and only after the user has checked the individual components.
   Read the vertical layer of each beam — in a rack the support beams sit **just
   under the top surface**. Don't assume uniform spacing.

7. **Punch holes at assembly level** (robust). Code in
   [build123d-reference.md](build123d-reference.md).

8. **Verify with a real multi-view render** (drawing/DXF projection). Compare
   **view-by-view** against the original drawing using the method in
   [verification-comparison.md](verification-comparison.md). Any mismatch → single
   fix → re-render that view → re-compare. Prefer a DXF drawing or in-memory
   projection — skip STL unless the user wants a mesh (it costs time and hides
   text/annotation).

> **Visual self-check before presenting a rendering/drawing.** Read the output as
> an IMAGE (the PNG), not the DXF text. Fix obvious problems first: nothing poking
> outside the frame/border, views (and their dimensions) not overlapping, and
> title-block text aligned one value per cell. Iterate the few geometry knobs —
> one `mpoint`, one `base`, one view-center — then re-render. Always inspect the
> rendered PNG.

## Project Structure · The Reusable Asset

The layout below is what Part A **produces** and Part B later **operates on** — it's
the mechanism that makes a modification a parameter edit instead of a geometry
rewrite:

```
<part_name>/                  # one engineering task = one directory
  params.py                   # ALL named constants: envelope W/D/H, profile dims,
                              #   hole positions/counts. The single place a dimension
                              #   change happens — "change one line" is literally true
  parts/                      # one BOM line item = one file, each a parameterized builder
    column.py                 #   def column(L, web, flange, t) -> Part
    rail.py
    gusset.py
    foot.py
  assembly.py                 # only imports parts and places them (Pos * Rot * part);
                              #   assembly-level holes punched here, not in parts/
  export.py                   # export_dxf / export_step / export_stl for the whole model
  verify/                     # renders + side-by-side PNGs vs the original drawing
  original/                   # source DWG/DXF/PNG + rendered reading copies
  out/                        # generated DXF/STEP/STL
```

- **`params.py` is the only home of numbers.** A modification is a param edit; no
  other file changes. This is the mechanism behind the "the model is an asset"
  promise — a dimension change is one line, not a re-read of the drawing.
- **`parts/` mirrors the BOM.** Filename = member name, so any single member can be
  rendered/exported in isolation for review (Part A step 4's sign-off).
- **`assembly.py` places, never rebuilds.** Structural change = editing a few lines of
  placement, not rewriting geometry. If you find yourself rebuilding a section in
  assembly code, you've misplaced it — it belongs in `parts/`.
- **`export.py` / `verify/` are read-only passes over the model.** Verification and
  delivery never contaminate geometry code.
- **The whole chain re-runs top to bottom**: `python3 assembly.py && python3 export.py`
  regenerates every deliverable. The asset is fully reproducible — no editor state,
  no partial updates. The DXF in `out/` is always a generated projection of
  `params.py + parts/ + assembly.py`, never a hand-edited file.
- **One honest caveat:** the exported DXF is a **freshly generated drawing** of the
  same geometry — it does not preserve the original file's layers, blocks, title
  block, or dimension styles, and a DWG source comes back as DXF, not DWG. If the
  user needs the original file itself changed, this skill is the wrong tool.

## Part B · Modify: Python Model → Changed Model

**Why this works:** the Python model is the **single source of truth** — change a
named parameter or one line of code and re-run; the whole model regenerates. No CAD
session, no history tree, no file locking, no re-parsing. And a drawing is literally
a projection of the 3D solid, so the drawing is just an export: change the model and
regenerate it. **Later edits never require re-reading the original drawing from
scratch.**

**When to use:** the user has an existing build123d/CadQuery model and wants a change
("make this rack 50 mm taller", "move these holes", "add a bracket"), or the user
reviewed a Part A reconstruction and asks for changes.

This is the executable protocol for an instruction like "make this rack 50 mm taller".

1. **Intake — ask at most a few questions, not an interrogation.**
   - Is there already a Python model (build123d/CadQuery)? If yes, skip
     reconstruction entirely.
   - What source file exists and where (DWG/DXF/PNG/STEP/STL)? **Never guess a
     path.**
   - Neither? Stop and ask what the user actually has.

2. **Restate the change in concrete terms before touching anything.** Which member(s),
   which dimension/feature, old → new value ("column 3 height: 800 → 850"). Vague
   magnitudes ("a bit bigger", "加高一点") are not executable — ask for a number or
   propose one and let the user confirm. If no parameter controls the requested
   change, the model is not parameterized enough: adding the parameter is itself a
   model edit, done the same way.

3. **Resolve member references by name, with a labeled render when ambiguous.** Users
   say "this beam", "中间那块板". Every member already has a stable name (filename =
   member name in `parts/`). When a reference is ambiguous, render the assembly with
   member labels and ask the user to point — never guess which part they mean.

4. **Modify loop**: state the change + its blast radius (changing `W` touches which
   other parts) → get user confirmation → edit the parameter → re-run → render
   **before/after side-by-side** → show the user and iterate.

5. **Safety floor**: never overwrite the user's source files (original drawing or
   their existing Python). Exports go to `out/` or a new filename. The deliverable is
   new files plus a change summary — not "your original file was edited in place".

6. **Source-format split.** STEP can be imported with `import_step` — but that gives
   **geometry, not parameters**: probe dimensions from the solid, then
   re-parameterize (the asset layout above) before the modify loop applies. STL is
   reference geometry only and cannot be re-parameterized. A STEP/STL-only input
   routes through Part A first (see the decision table above).

## Engineering Awareness

Build the model **the way a workshop would fabricate it**, not as an arbitrary stack of solids.

- **Reusable profiles/members.** Define each cross-section once as a parameterized builder (e.g. `channel(L, 80, 40, 5)` for 槽钢 8#) and reuse it for every column, rail, and brace. One definition = consistent section = fewer source-of-truth errors.
- **Module by part/function, not by face.** Give each part its own build function (columns, rails, straps, gussets, feet, cover) returning a `Part`. This mirrors the BOM line items and lets you inspect or export a single member.
- **Split into sub-assemblies where the drawing splits them.** If the drawing groups things (a deck frame, a base, a cover), build each group separately, then fuse. Keeps components movable and matches how it is welded/assembled.
- **Parameters at the top, as named constants** (`W, D, H, T_PLATE, WEB, FLANGE, T, LEG`), derived from the envelope and the profile. Positions computed from them — avoids magic numbers and makes a dimension change a one-line edit.
- **Leave fabrication allowances** — members meeting at corners should touch/overlap so the welded whole is one connected solid; add feet, gussets, and stiffeners where the drawing shows them.
- **Print/units = mm**, all members on the same coordinate frame, Z-up.
- **Count is a designed value, not a fill.** The BOM gives counts (`6只`, `各2只`); place exactly that many, at the drawn grid.
- **NO speculative members.** Every member you add must trace to a view you read AND a BOM line. If you catch yourself adding something "to make it look right" — a strap, an extra beam, an extra bracket — STOP. It is almost always wrong. In practice one run invented "6 flat straps (扁钢)"
that do not exist on the drawing at all; the user had to point out there were
none. When a callout half-read looks like a part, re-read it against the view; if
you cannot see it, either read it or ask — never assume it into existence. A member that is not in the drawing will NOT be "approximately fine"; it is a wrong part inside the model.
- **Consider mechanical/structural soundness.** Think about how the part will actually carry load and stay rigid — supports under the top surface, stiffeners/braces where the drawing shows them, members tied at corners, not floating. When the drawing is ambiguous or a member looks unsupported, reason about stability (is it braced in both directions? would it rack under load?) rather than blindly copying geometry. A stable arrangement that matches the drawing is the goal; flag any placement that looks mechanically wrong to the user before building it. **When making a stability/structural judgment call, also confirm it with the user** — ask whether your assumption about how the load-bearing/bracing works matches their intent, and let them approve before you build.

## Common Mistakes

### Part A · Reconstruct

| Mistake | Fix |
|---|---|
| Guessed a height then changed it repeatedly | Read once, then stop changing |
| **Read the WRONG number as the height** (`880` was a width, height `500`) | Cross-check each number in two matching views; ask about any single unchecked number; assert bbox == envelope on the skeleton |
| **Profile/rail not centered** → bbox balloons past the envelope | Center the sketch on its centroid; pass the true center, not an edge, to `beam_*` |
| **Invented a member** (e.g. added 扁钢 that don't exist) | No speculative members — every part traces to a read view + BOM line |
| Turned a `长442` legend/profile into a placed member | Ask "legend or part?" |
| Put support beams mid-frame | Beams sit under the top surface |
| Judged a frame from a matplotlib **shaded mesh** (blob hides topology) | Use an edge-line projection (projected visible/hidden edges as polylines) — that is the correct matplotlib use |
| Live 3D-viewer screenshots (e.g. ocp_vscode) | Render edge-line projections headlessly |
| Silently guessed a position/count | Ask the user |
| Tried to parse DXF/DWG entities for dims/text (mojibake, mis-reads) | Render the drawing to a PNG and read it visually — crop/rotate/zoom/compare |

### Part B · Modify

| Mistake | Fix |
|---|---|
| Guessed which member "this beam" / "中间那块板" means | Labeled render + ask the user to point — never guess |
| Rewrote geometry to make a change | Edit the parameter in `params.py` — `assembly.py` places, never rebuilds |
| Changed a parameter without stating its blast radius | State what else the change touches, get confirmation, then edit |
| Overwrote the user's source files | Exports go to `out/` or a new filename |
| Re-read the original drawing to make an edit | The Python model is the source of truth — edit the model, regenerate the drawing |

## When Unsure — ASK

| Excuse | Reality |
|---|---|
| "I'll guess, it's probably right" | Wrong view mapping invalidates everything; re-ask is one message, rebuild is many |
| "The drawing is low-res" | Ask the user to confirm the ambiguous value |
| "I'll infer from symmetry" | Symmetry is a hypothesis, not a reading |

**If interpretation is uncertain, ask a specific question** (which view is this?
which layer are these beams on? is this a legend or a member?) rather than producing
a plausible-but-wrong model.

## Skill Files & Tools

```
cad-drawing-to-model/
  SKILL.md                       # this: decision entry, shared principles, Part A / Part B workflows
  reading-drawings.md            # how to read views / BOM / dimensions from the drawing (Part A)
  build123d-reference.md         # verified build123d code: sections, rotation, holes, DXF/STL export
  verification-comparison.md     # how to compare the rendered view against the original drawing
  tools/
    render_dxf.py                # any DXF -> crisp PNG for VISUAL READING (not parsing)
    dump_dims.py                 # cross-check: every dimension's measured value + callout text
    render_part.py               # build123d Part -> orthographic + iso edge-line PNGs (verify)
    export_drawing.py            # Part -> dimensioned A4 technical drawing (DXF + PNG, white bg)
```