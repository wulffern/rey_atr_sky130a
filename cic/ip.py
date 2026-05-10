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


def expand_row(row, c, target_c):
    """
    Expand a base 19-col pattern row to (17 + target_c) columns.

    Step 1 - active widening: duplicate column 9 (c-2) times. This is the
        same rule the runtime copyColumns(offset=9, length=1, count=c-2)
        applies, which widens the diff/poly/M1/M2 active region of the
        device.
    Step 2 - bulk-fill padding: duplicate column 3 and column 15 to bring
        the row to the target width. Both columns sit in the bulk-fill
        region between tap edge and active region for every layer of
        BULKP/BULKP2/BULKN/BULKN2 and the *TAP* cells, so duplicating
        them preserves the per-layer filler character (- or x) without
        disturbing the device or the tap edges.
    """
    if len(row) != BASE_WIDTH:
        raise ValueError(f"expected {BASE_WIDTH}-col row, got {len(row)}: {row!r}")

    n_active = c - 2
    expanded = row[:9] + row[9] * n_active + row[9:]

    # All padding goes on the left so the drain marker (originally at
    # col 11 in M2 row 9) lands at the same column across every contact
    # count: col 11 + n_active + pad_left = 11 + (c-2) + (target_c-c) =
    # 9 + target_c. The right tap drifts left with smaller variants
    # but stays at the cell's right edge because the pad is inserted
    # before col 3 of the device, after the left tap.
    pad_left = target_c - c
    if pad_left > 0:
        expanded = expanded[:3] + expanded[3] * pad_left + expanded[3:]
    return expanded


def expand_layer(layer_entry, c, target_c):
    layer = layer_entry[0]
    return [layer] + [expand_row(r, c, target_c) for r in layer_entry[1:]]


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
        ("TAPTOP",  None,            f"{t}TAPTOP",   []),
        ("TAPBOT",  None,            f"{t}TAPBOT",   []),
    ]


def variant_name(base, suffix):
    if suffix == "LVT_5F0":
        return f"LVT_{base}5F0"
    return f"{base}{suffix}"


def top_spice(name):
    return {
        "name": f"{name}TOP",
        "spice": [
            f".subckt {name}TOP B",
            f"xa1 {name}TAPBOT",
            f"xa2 D2 G2 S2 B {name}1F2",
            f"xa3 D3 G3 S3 B {name}5F0",
            f"xa4 {name}TAPTOP",
            f"xb1 {name}TAPBOT",
            f"xb2 D4 G4 S4 B {name}1F2",
            f"xb3 D5 G5 S5 B {name}5F0",
            f"xb4 {name}TAPTOP",
            ".ends",
        ],
    }


PMOS_BOUNDARY_YOFFSET = 10  # vertical-grid units; gap at NMOS->PMOS seam to clear NWELL extension


def combined_top_spice():
    """Top-level wrapper that stacks every *CTOP cell. Uniform widths
    let them tile cleanly. With prefix=REYATR_ in ip.json this becomes
    REYATR_TOP. NMOS goes first (bottom), PMOS second (top); the first
    PMOS instance carries a yoffset so the NWELL doesn't overlap the
    NMOS NDIFF below it."""
    instances = []
    i = 0
    order = [t for t in ("N", "P") if t in TYPES]  # NMOS bottom, PMOS top
    first_pmos = True
    for t in order:
        for c in CONTACTS:
            i += 1
            line = f"x{i} B {t}CH_{c}CTOP"
            if t == "P" and first_pmos:
                line += f" yoffset={PMOS_BOUNDARY_YOFFSET}"
                first_pmos = False
            instances.append(line)
    return {
        "name": "TOP",
        "spice": [".subckt TOP B", *instances, ".ends"],
    }


def main():
    abstract_cells = load_abstract_cells()

    cells_out = []
    cells_list = []  # matches the previous cells.json (only *1F2 and *5F0)

    for t in TYPES:
        for c in CONTACTS:
            base = f"{t}CH_{c}C"
            for suffix, intermediate, base_pattern, extra_layers in variants_for_type(t):
                name = variant_name(base, suffix)
                cells_out.append(
                    build_concrete(name, c, TARGET_C, abstract_cells, base_pattern, intermediate, extra_layers)
                )
            cells_out.append(top_spice(base))

            cells_list.append(f"{base}1F2")
            cells_list.append(f"{base}5F0")

    cells_out.append(combined_top_spice())

    out = {"cells": cells_out}
    with open(OUT_PATH, "w") as f:
        json.dump(out, f, indent=2)

    with open(CELLS_LIST_PATH, "w") as f:
        f.write("CELLS = " + " ".join(cells_list))
    with open(CELLS_JSON_PATH, "w") as f:
        json.dump(cells_list, f)


if __name__ == "__main__":
    main()
