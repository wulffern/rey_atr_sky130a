#!/usr/bin/env python3
"""
Generate transistors_uniform.json with uniform-width concrete cells.

The hand-curated abstract patterns in transistors.json are 19 columns
wide. The previous alltran.json used inherit + copyColumns to widen the
active region at runtime, producing variable-width cells per contact
count (2C, 4C, 8C, 12C). This generator instead expands the patterns at
generation time so every variant ends up at the same target width
(target = the largest contact count), making *CTOP cells drop-in
replacements for one another at the parent level.
"""
import json
import os

CIC_DIR = os.path.dirname(os.path.abspath(__file__))
TRANSISTORS_PATH = os.path.join(CIC_DIR, "transistors.json")
OUT_PATH = os.path.join(CIC_DIR, "transistors_uniform.json")
RES_OUT_PATH = os.path.join(CIC_DIR, "resistors_uniform.json")
TOP_OUT_PATH = os.path.join(CIC_DIR, "top.json")
CELLS_LIST_PATH = os.path.join(CIC_DIR, "cells")
CELLS_JSON_PATH = os.path.join(CIC_DIR, "cells.json")

TYPES = ["P", "N"]
CONTACTS = [2,4,6, 8]
TARGET_C = max(CONTACTS)  # uniform target contact count
BASE_WIDTH = 19           # base abstract pattern width in columns


def load_abstract_cells():
    with open(TRANSISTORS_PATH) as f:
        data = json.load(f)
    cells = {}
    for c in data["cells"]:
        if isinstance(c, dict) and "name" in c:
            cells[c["name"]] = c
    return cells


# Layers that should keep their base 19-col pattern (no active widening,
# no left-pad). All G/S/D/B port markers on M2 and VIA1 then sit at
# constant cell columns (G@4, S@7, D@11) across every contact count, so
# the externally visible M2 routing tracks align across variants. Other
# layers (PO, OD, M1, ...) still active-widen and left-pad so the device
# and the well-tap edges behave normally.
FIXED_LAYERS = {}


def expand_row(row, c, target_c, layer=None):
    """
    Expand a base 19-col pattern row to (17 + target_c) columns.

    For layers in FIXED_LAYERS: keep the base 19 cols unchanged and
        right-pad with dashes to the target width. Marker positions on
        M2/VIA1 stay at their base columns for every contact count.

    For everything else:
        Step 1 - active widening: duplicate column 9 (c-2) times.
        Step 2 - pad inserted between the active region and the right
            tap (at base col 16, shifted by step 1's n_active inserts).
            This pins the active device to the LEFT side of the cell -
            the active region keeps its base columns and the empty
            bulk fill goes on the right - while the right tap still
            lands at the cell's right edge.
    """
    if len(row) != BASE_WIDTH:
        raise ValueError(f"expected {BASE_WIDTH}-col row, got {len(row)}: {row!r}")

    target_len = BASE_WIDTH + (target_c - 2)  # 25 cols for target_c=8

    if layer in FIXED_LAYERS:
        return row + "-" * (target_len - len(row))

    n_active = c - 2
    expanded = row[:9] + row[9] * n_active + row[9:]
    pad = target_c - c
    if pad > 0:
        # Split pad evenly between right (before the right tap) and
        # left (after the left tap) so the active device is centered
        # inside the guard ring.
        pad_left = pad // 2
        pad_right = pad - pad_left
        right_pos = 16 + n_active
        expanded = expanded[:right_pos] + "-" * pad_right + expanded[right_pos:]
        expanded = expanded[:3] + "-" * pad_left + expanded[3:]
    return expanded


def expand_layer(layer_entry, c, target_c):
    layer = layer_entry[0]
    return [layer] + [expand_row(r, c, target_c, layer) for r in layer_entry[1:]]


def build_concrete(name, c, target_c, abstract_cells, base_pattern, intermediate, extra_layers):
    base = abstract_cells[base_pattern]
    cell = {"name": name}

    for f in ("class", "yoffset", "xoffset", "widthoffset", "minPolyLength", "beforePlace"):
        if f in base:
            cell[f] = base[f]

    if intermediate is not None:
        inter = abstract_cells[intermediate]
        for f in ("xoffset", "meta", "type", "beforePlace"):
            if f in inter:
                cell[f] = inter[f]

    cell["abstract"] = 0

    layers = [expand_layer(le, c, target_c) for le in base["fillCoordinatesFromStrings"]]
    if intermediate is not None:
        inter = abstract_cells[intermediate]
        for le in inter.get("fillCoordinatesFromStrings", []):
            if le[0] in extra_layers:
                layers.append(expand_layer(le, c, target_c))
    cell["fillCoordinatesFromStrings"] = layers

    return cell


def variants_for_type(t):
    """Return list of (suffix, intermediate, base_pattern, extra_layers) per type."""
    return [
        ("1F2",     f"{t}CH",        f"BULK{t}",     []),
        ("5F0",     f"{t}CH2",       f"BULK{t}2",    []),
        # LVT_5F0 is named with a different prefix (LVT_<base>5F0)
        ("LVT_5F0", f"{t}CH3",       f"BULK{t}2",    [f"{'P' if t=='P' else 'N'}LVT"]),
    ]


def build_shared_tap(t, is_top, abstract_cells):
    """Build the shared TAPTOP/TAPBOT for one transistor type ('P' or
    'N'). For t='P' the cell carries the PMOS body tap (NTAP + NTAPC
    from PTAPTOP/PTAPBOT) inside NWELL. For t='N' it carries the NMOS
    body tap (PTAP + PTAPC from NTAPTOP/NTAPBOT) inside PSUB. Built at
    c=target_c so the M1 strap is full-width and continuous, and used
    by every contact-count variant of that type."""
    base_name = ("PTAPTOP" if t == "P" else "NTAPTOP") if is_top else \
                ("PTAPBOT" if t == "P" else "NTAPBOT")
    src = abstract_cells[base_name]
    layers = [expand_layer(le, TARGET_C, TARGET_C) for le in src["fillCoordinatesFromStrings"]]
    cell = {
        "name": f"{t}CH_TAP{'TOP' if is_top else 'BOT'}",
        "class": src.get("class", "cIcCore::PatternTile"),
        "abstract": 0,
        "yoffset": src.get("yoffset", -0.5),
        "xoffset": src.get("xoffset", -1.5),
        "widthoffset": src.get("widthoffset", -2),
        "fillCoordinatesFromStrings": layers,
    }
    if "beforePlace" in src:
        cell["beforePlace"] = src["beforePlace"]
    return cell


def variant_name(base, suffix):
    if suffix == "LVT_5F0":
        return f"LVT_{base}5F0"
    return f"{base}{suffix}"


def top_spice(name, t):
    tap_bot = f"{t}CH_TAPBOT"
    tap_top = f"{t}CH_TAPTOP"
    return {
        "name": f"{name}TOP",
        "spice": [
            f".subckt {name}TOP B",
            f"xa1 {tap_bot}",
            f"xa2 D2 G2 S2 B {name}1F2",
            f"xa3 D3 G3 S3 B {name}5F0",
            f"xa4 {tap_top}",
            f"xb1 {tap_bot}",
            f"xb2 D4 G4 S4 B {name}1F2",
            f"xb3 D5 G5 S5 B {name}5F0",
            f"xb4 {tap_top}",
            ".ends",
        ],
    }


PMOS_BOUNDARY_YOFFSET = 10  # vertical-grid units; gap at NMOS->PMOS seam to clear NWELL extension


# --- Resistor generation -------------------------------------------------
#
# Unit-based GdsPatternHighResistor cells in the RPPO family. Each
# variant is built around a fixed unit stripe (constant L and W) so
# R_unit is the same everywhere. Uniform poly spacing: every DMYPO and
# POR stripe is at the same 4-col pitch.
#
# Layout (cols 0-indexed) for an N-unit cell:
#   0..2    : PTAP+M1+PTAPC guardring (left), B port marker at col 1
#   3       : gap (M1 break between guard and inner)
#   4       : DMYPO (left dummy poly)
#   5..7    : empty (3 cols of poly pitch)
#   8       : POR stripe 1
#   9..11   : empty
#   12      : POR stripe 2          (for N >= 2)
#   ...                              (stripes at 8 + 4*i)
#   4N+4    : POR stripe N
#   4N+5..7 : empty
#   4N+8    : DMYPO (right dummy)
#   4N+9    : gap
#   4N+10..12 : PTAP+M1+PTAPC guardring (right)
# Cell width = 4*N + 13 cols.
#
# Companion RPPO{N}_TAPTOP / RPPO{N}_TAPBOT cells provide the horizontal
# guardring strap, matching the *TAPTOP / *TAPBOT family for transistors.
# RPPO{N}_TOP / RPPO_P{N}_TOP SPICE wrappers stack TAPBOT + RPPO + TAPTOP.

RES_ROWS = 12
TAP_ROWS = 7
GUARD_W = 3  # vertical guard width on each side


def _res_cell_cols(N):
    return 4 * N + 13


def _stripe_cols(N):
    return [8 + 4 * i for i in range(N)]


def _inner_range(N):
    cols = _res_cell_cols(N)
    return 4, cols - 5  # inner_start (left DMYPO) .. inner_end (right DMYPO)


def _por_rows(N):
    cols = _res_cell_cols(N)
    rows = ["-" * cols, "-" * cols]
    for _ in range(RES_ROWS - 2):
        row = ["-"] * cols
        for sc in _stripe_cols(N):
            row[sc] = "X"
        rows.append("".join(row))
    return rows


def _dmypo_rows(N):
    cols = _res_cell_cols(N)
    left, right = _inner_range(N)
    rows = ["-" * cols, "-" * cols]
    for _ in range(RES_ROWS - 2):
        row = ["-"] * cols
        row[left] = "X"
        row[right] = "X"
        rows.append("".join(row))
    return rows


def _cpoxr_rows(N):
    cols = _res_cell_cols(N)
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
        if r in (2, 3, RES_ROWS - 2, RES_ROWS - 1):
            for sc in _stripe_cols(N):
                row[sc] = "X"
        rows.append("".join(row))
    return rows


def _ptap_rows(N):
    """Vertical guardring on left/right edges, all rows."""
    cols = _res_cell_cols(N)
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
        for c in range(GUARD_W):
            row[c] = "X"
        for c in range(cols - GUARD_W, cols):
            row[c] = "X"
        rows.append("".join(row))
    return rows


def _ptapc_rows(N):
    """PTAP contact in central rows of the guard."""
    cols = _res_cell_cols(N)
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
        if r in (3, 4, 5, 6, 7, 8):
            row[1] = "X"
            row[cols - 2] = "X"
        rows.append("".join(row))
    return rows


def _m1_rows(N, mode):
    cols = _res_cell_cols(N)
    sc = _stripe_cols(N)
    inner_start, inner_end = _inner_range(N)
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
        # Always: vertical guard M1 on both edges
        for c in range(GUARD_W):
            row[c] = "X"
        for c in range(cols - GUARD_W, cols):
            row[c] = "X"
        # B port marker at row 5 col 1 (inside left guard)
        if r == 5:
            row[1] = "B"
        # Inner trunks (separated from guard by a 1-col gap on each side)
        if mode == "P":
            if r == 0:
                for c in range(inner_start, inner_end + 1):
                    row[c] = "X"
                row[inner_start] = "N"
            elif r in (1, 2, 3):
                for c in sc:
                    row[c] = "X"
            elif r in (RES_ROWS - 2, RES_ROWS - 1):
                for c in range(inner_start, inner_end + 1):
                    row[c] = "X"
                row[inner_end] = "P"
        elif mode == "S":
            if r == 0:
                row[sc[0]] = "N"
                for k in range((N - 1) // 2):
                    for c in range(sc[2 * k + 1], sc[2 * k + 2] + 1):
                        row[c] = "X"
                row[sc[-1]] = "P"
            elif r in (1, 2, 3):
                for c in sc:
                    row[c] = "X"
            elif r in (RES_ROWS - 2, RES_ROWS - 1):
                for k in range(N // 2):
                    for c in range(sc[2 * k], sc[2 * k + 1] + 1):
                        row[c] = "X"
        rows.append("".join(row))
    return rows


def _build_resistor(name, N, mode):
    return {
        "name": name,
        "class": "Gds::GdsPatternHighResistor",
        "yoffset": -0.5,
        "xoffset": -0.5,
        "polyWidthAdjust": 0,
        "abstract": 0,
        "afterNew": {
            "horizontalGridMultiplier": 1,
            "verticalGridMultiplier": 1,
        },
        "beforePlace": {
            "addEnclosuresByRectangle": [
                ["PO", [0, 2, "width", 6], ["OP"]],
                ["PO", ["self"], ["PWT"]],
            ]
        },
        "fillCoordinatesFromStrings": [
            ["POR"]   + _por_rows(N),
            ["DMYPO"] + _dmypo_rows(N),
            ["CPOXR"] + _cpoxr_rows(N),
            ["PTAP"]  + _ptap_rows(N),
            ["PTAPC"] + _ptapc_rows(N),
            ["M1"]    + _m1_rows(N, mode),
        ],
    }


def _tap_rows(N, layer, is_top):
    """Rows for a TAP cell. PTAP and M1 share the same shape: horizontal
    strap in the middle (rows 2-4), vertical guard at the edge that abuts
    the resistor (rows 5-6 for TAPTOP, 0-1 for TAPBOT). PTAPC is a single
    contact row inside the horizontal strap."""
    cols = _res_cell_cols(N)
    rows = []
    for r in range(TAP_ROWS):
        row = ["-"] * cols
        is_strap = r in (2, 3, 4)
        is_guard = (r in (5, 6) and is_top) or (r in (0, 1) and not is_top)
        if layer in ("PTAP", "M1"):
            if is_strap:
                row = ["X"] * cols
            elif is_guard:
                for c in range(GUARD_W):
                    row[c] = "X"
                for c in range(cols - GUARD_W, cols):
                    row[c] = "X"
        elif layer == "PTAPC":
            if r == 3:
                margin = 4
                for c in range(margin, cols - margin):
                    row[c] = "X"
        rows.append("".join(row))
    return rows


def _build_tap(N, is_top):
    suffix = "TOP" if is_top else "BOT"
    return {
        "name": f"RPPO{N}_TAP{suffix}",
        "class": "cIcCore::PatternTile",
        "abstract": 0,
        "yoffset": -0.5,
        "xoffset": -0.5,
        "fillCoordinatesFromStrings": [
            ["PTAP"]  + _tap_rows(N, "PTAP",  is_top),
            ["M1"]    + _tap_rows(N, "M1",    is_top),
            ["PTAPC"] + _tap_rows(N, "PTAPC", is_top),
        ],
    }


def _build_wrapper(name, inner_cell, N):
    return {
        "name": name,
        "spice": [
            f".subckt {name} P N B",
            f"xa1 RPPO{N}_TAPBOT",
            f"xa2 P N B {inner_cell}",
            f"xa3 RPPO{N}_TAPTOP",
            ".ends",
        ],
    }


# Variants by (resistor cell name, unit count, series/parallel mode).
RESISTOR_VARIANTS = [
    ("RPPO1",   1,  "P"),
    ("RPPO2",   2,  "S"),
    ("RPPO4",   4,  "S"),
    ("RPPO8",   8,  "S"),
    ("RPPO16", 16,  "S"),
#    ("RPPO_P2",   2,  "P"),
#    ("RPPO_P4",   4,  "P"),
#    ("RPPO_P8",   8,  "P"),
#    ("RPPO_P16", 16,  "P"),
]


def write_resistors():
    cells = []
    # 1. Resistor cells
    for name, N, mode in RESISTOR_VARIANTS:
        cells.append(_build_resistor(name, N, mode))
    # 2. Per-width tap cells (one pair per unique N)
    for N in sorted({N for _, N, _ in RESISTOR_VARIANTS}):
        cells.append(_build_tap(N, is_top=True))
        cells.append(_build_tap(N, is_top=False))
    # 3. SPICE wrappers stacking tap + resistor + tap
    for name, N, _mode in RESISTOR_VARIANTS:
        cells.append(_build_wrapper(f"{name}_TOP", name, N))
    with open(RES_OUT_PATH, "w") as f:
        json.dump({"cells": cells}, f, indent=2)


def resistor_wrapper_names():
    return [f"{name}_TOP" for name, _N, _mode in RESISTOR_VARIANTS]


# --- Top-level cell ------------------------------------------------------


def combined_top_spice():
    """Top-level wrapper that stacks every *CTOP cell plus the resistor
    wrappers. With prefix=REYATR_ in ip.json this becomes REYATR_TOP.
    NMOS goes first (bottom), PMOS second (top, with yoffset on the first
    PMOS to clear the NWELL extension), then resistor wrappers."""
    instances = []
    i = 0
    order = [t for t in ("N", "P") if t in TYPES]
    first_pmos = True
    for t in order:
        for c in CONTACTS:
            i += 1
            line = f"x{i} B {t}CH_{c}CTOP"
            if t == "P" and first_pmos:
                line += f" yoffset={PMOS_BOUNDARY_YOFFSET}"
                first_pmos = False
            instances.append(line)
    for wrapper in resistor_wrapper_names():
        i += 1
        instances.append(f"x{i} P{i} N{i} B {wrapper}")
    return {
        "name": "TOP",
        "spice": [".subckt TOP B", *instances, ".ends"],
    }


def main():
    abstract_cells = load_abstract_cells()

    cells_out = []
    cells_list = []  # matches the previous cells.json (only *1F2 and *5F0)

    # One TAPTOP and one TAPBOT per transistor type (PMOS and NMOS),
    # shared across every contact-count variant of that type. PMOS tap
    # is NTAP/NTAPC inside NWELL; NMOS tap is PTAP/PTAPC inside PSUB.
    for t in TYPES:
        cells_out.append(build_shared_tap(t, is_top=False, abstract_cells=abstract_cells))
        cells_out.append(build_shared_tap(t, is_top=True,  abstract_cells=abstract_cells))

    for t in TYPES:
        for c in CONTACTS:
            base = f"{t}CH_{c}C"
            for suffix, intermediate, base_pattern, extra_layers in variants_for_type(t):
                name = variant_name(base, suffix)
                cells_out.append(
                    build_concrete(name, c, TARGET_C, abstract_cells, base_pattern, intermediate, extra_layers)
                )
            cells_out.append(top_spice(base, t))

            cells_list.append(f"{base}1F2")
            cells_list.append(f"{base}5F0")

    write_resistors()

    out = {"cells": cells_out}
    with open(OUT_PATH, "w") as f:
        json.dump(out, f, indent=2)

    with open(CELLS_LIST_PATH, "w") as f:
        f.write("CELLS = " + " ".join(cells_list))
    with open(CELLS_JSON_PATH, "w") as f:
        json.dump(cells_list, f)

    # TOP must be loaded after every cell it references (transistor
    # *CTOP wrappers in transistors_uniform.json and resistor *_TOP
    # wrappers in resistors_uniform.json), so write it to a separate
    # file that ip.json includes last.
    with open(TOP_OUT_PATH, "w") as f:
        json.dump({"cells": [combined_top_spice()]}, f, indent=2)

    


if __name__ == "__main__":
    main()
