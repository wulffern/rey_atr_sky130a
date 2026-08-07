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

#- The placement unit, 0.4 um. Heights are already on it for free: the
#- vertical grid is 0.4, a device is 4.000 and a tap 2.400.
#-
#- Widths are not, and cannot be padded onto it. The pattern pitch is
#- 0.32, and the cell's box is deliberately two columns narrower than
#- the cell is drawn -- that is what makes the guard rings of two
#- abutted columns overlap instead of merely touching. widthoffset is a
#- qreal, so the box can be moved by a fraction of a column, but moving
#- it at all eats the overlap: measured, snapping the box to 0.4 breaks
#- every *CTOP cell whose width was not already on the unit, in both
#- directions, with "this layer can't abut or partially overlap between
#- subcells", and leaves 6C alone precisely because 6C already lands
#- there. widthoffset -2 is load bearing.
#-
#- A width lands on 0.4 by itself when (14 + C) is a multiple of five,
#- so C = 6, 11, 16, 21 give 6.40, 8.00, 9.60, 11.20 with widthoffset
#- untouched and every CTOP still clean -- measured. Getting the unit
#- therefore means choosing those contact counts, which changes the
#- device widths a design gets, not padding the ones we have.
GRID_UM = 0.4

TYPES = ["P", "N"]
CONTACTS = [2,3,4,5,6,7,8,9,10,11]
TARGET_C = max(CONTACTS)  # the widest variant; widths are per cell now

#- 2 is the floor and 11 the ceiling. 1C is not a transistor worth
#- having -- expand_row would duplicate the active column minus once,
#- which leaves the base pattern unwidened rather than narrowed, so a
#- 1C cell is a 2C cell that lies about its width.
#-
#- 11 and not 12 because 11C is 8.000 um: (14 + C) x 0.32 lands on the
#- 0.4 um placement unit exactly when (14 + C) is a multiple of five, so
#- of everything in range only 6C (6.40) and 11C (8.00) do. Making 11
#- the ceiling puts the widest cell in the library on the unit, which is
#- the one a top level placement has to count in.
BASE_WIDTH = 19           # base abstract pattern width in columns


def _tech_units():
    """(db per pattern column, db per placement grid step) from the tech."""
    import json as _json
    with open(os.path.join(CIC_DIR, "sky130.tech")) as f:
        tech = _json.loads("\n".join(
            l for l in f if not l.strip().startswith("//")))
    rules = tech["rules"]
    gamma = tech["technology"]["gamma"]
    return rules["ROUTE"]["horizontalgrid"] * gamma, int(GRID_UM * 10000)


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


def _runs(row):
    """Contiguous runs of metal in a pattern row, as (start, end) pairs."""
    out, start = [], None
    for i, ch in enumerate(row + "-"):
        if ch != "-":
            if start is None:
                start = i
        elif start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _tie_drain_to_gate(rows, drain="D", gate="G"):
    """Fill the gap between the drain run and the gate column.

    In every REYATR pattern the drain run stops exactly one empty column
    short of the gate's vertical, on the same row. So a diode connection
    is one character: no via, no routing layer, nothing outside the
    abutment box, and nothing for a router to get wrong. Returns False
    if the pattern does not have that shape, rather than guessing.
    """
    grow = next((r for r in rows if gate in r), None)
    if grow is None:
        return False
    gcol = grow.index(gate)
    drow = next((i for i, r in enumerate(rows) if drain in r), None)
    if drow is None:
        return False
    row = rows[drow]
    run = next((r for r in _runs(row) if r[0] <= row.index(drain) <= r[1]), None)
    if run is None or run[1] >= gcol:
        return False
    #- the gate's own vertical on the drain's row
    if row[gcol] == "-":
        return False
    if any(ch != "-" for ch in row[run[1] + 1:gcol]):
        return False
    rows[drow] = row[:run[1] + 1] + "x" * (gcol - run[1] - 1) + row[gcol:]
    return True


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


def build_diode(cell):
    """A diode connected twin of a transistor cell, tied inside the cell.

    Same device, same box, same everything but one character of M1. A
    netlist that shorts a gate to its own drain gets this cell instead
    of the plain one and needs no tie drawn at assembly, which is the
    cheapest connection in the library: no via, no routing layer, and
    nothing crossing the channel that the nets with somewhere to go
    need.
    """
    import copy
    out = copy.deepcopy(cell)
    out["name"] = cell["name"] + "D"
    tied = False
    for entry in out["fillCoordinatesFromStrings"]:
        if entry[0] != "M1":
            continue
        rows = entry[1:]
        tied = _tie_drain_to_gate(rows)
        entry[1:] = rows
    if not tied:
        return None
    return out


def variants_for_type(t):
    """Return list of (suffix, intermediate, base_pattern, extra_layers) per type."""
    return [
        ("1F2",     f"{t}CH",        f"BULK{t}",     []),
        ("5F0",     f"{t}CH2",       f"BULK{t}2",    []),
        # LVT_5F0 is named with a different prefix (LVT_<base>5F0)
        ("LVT_5F0", f"{t}CH3",       f"BULK{t}2",    [f"{'P' if t=='P' else 'N'}LVT"]),
    ]


def tap_name(t, c, is_top):
    """Name of the tap cell that belongs to <t>CH_<c>C* devices.

    cicpy derives the tap of a stack from the device cell name: it
    replaces the trailing ``C<n>F<n>`` with ``CTAPBOT`` / ``CTAPTOP``
    (``CellGroup._tap_name``). So ``REYATR_NCH_8C5F0`` looks for
    ``REYATR_NCH_8CTAPBOT``, and a tap called ``NCH_TAPBOT`` is never
    found -- the stack is silently left untapped, or worse, an old
    ``8CTAPBOT`` left over from an earlier generation is picked up.
    One tap pair per contact count keeps that lookup honest. The cells
    are uniform width, so the pairs are identical apart from the name.
    """
    return f"{t}CH_{c}CTAP{'TOP' if is_top else 'BOT'}"


def build_shared_tap(t, is_top, abstract_cells, name, c=None):
    """Build a TAPTOP/TAPBOT for one transistor type ('P' or 'N').

    For t='P' the cell carries the PMOS body tap (NTAP + NTAPC from
    PTAPTOP/PTAPBOT) inside NWELL. For t='N' it carries the NMOS body
    tap (PTAP + PTAPC from NTAPTOP/NTAPBOT) inside PSUB. Built at
    c=target_c so the M1 strap is full-width and continuous, which is
    what lets one shape serve every contact-count variant."""
    base_name = ("PTAPTOP" if t == "P" else "NTAPTOP") if is_top else \
                ("PTAPBOT" if t == "P" else "NTAPBOT")
    src = abstract_cells[base_name]
    #- the tap has to be the width of the device it caps. It was built
    #- at TARGET_C, which was invisible while every device was that wide
    #- and puts an 8.32 um tap on a 5.76 um column the moment they are not
    c = TARGET_C if c is None else c
    layers = [expand_layer(le, c, c) for le in src["fillCoordinatesFromStrings"]]
    cell = {
        "name": name,
        "class": src.get("class", "cIcCore::PatternTile"),
        "abstract": 0,
        "yoffset": src.get("yoffset", -0.5),
        "xoffset": src.get("xoffset", -1.5),
        "widthoffset": src.get("widthoffset", -2),
        "fillCoordinatesFromStrings": layers,
    }
    if "beforePlace" in src:
        cell["beforePlace"] = src["beforePlace"]

    #- Mark the strap as the body port. Without it the tap contributes
    #- geometry with no label, LVS extracts it as an unnamed node and the
    #- stacked cell fails pin matching: "no pin, node is 0" against the
    #- schematic's B. The devices and nets match, only the pins do not.
    #- The marker goes on M1, the same layer the transistor cells put
    #- their own B port on, in the middle of the horizontal strap.
    _mark_body_port(layers)
    return cell


def _mark_body_port(layers, port="B", layer="M1"):
    """Put a port marker in the middle of a tap cell's strap row.

    One marker, not two, and that is a limitation rather than a choice.
    The device patterns have the same shortcoming: BULKN/BULKP mark only
    the left tap column as B, so the right column extracts as an unnamed
    node and LVS reports it as a pin with no match.

    Marking both columns is what the pattern language is supposed to
    allow. ciccreator's parser reuses an existing port when it meets a
    repeated marker (patterntile.cpp: getPort(c) before new Port(c)), and
    Port::set appends each rectangle to alternates_rectangles_, so the
    port really does end up holding both shapes. It does not survive
    being written out: Port::toJson emits Rect::toJson, a single
    rectangle, and the alternates are dropped. Marking both columns
    therefore just moves the single label from the left column to the
    right one, which was measured, and helps nothing.

    Closing it takes three changes together: Port::toJson has to emit the
    alternates, cicpy's Port has to read them back, and MagicPrinter has
    to write a label per rectangle. Until then one column stays unnamed.
    """
    for entry in layers:
        if entry[0] != layer:
            continue
        rows = entry[1:]
        #- the strap is the widest run of the cell, pick the fullest row
        best = max(range(len(rows)), key=lambda i: rows[i].count("X") + rows[i].count("x"))
        row = rows[best]
        cols = [c for c, ch in enumerate(row) if ch in "Xx"]
        if not cols:
            return
        c = cols[len(cols)//2]
        entry[1 + best] = row[:c] + port + row[c+1:]
        return


def variant_name(base, suffix):
    if suffix == "LVT_5F0":
        return f"LVT_{base}5F0"
    return f"{base}{suffix}"


def top_spice(name, t, c):
    tap_bot = tap_name(t, c, is_top=False)
    tap_top = tap_name(t, c, is_top=True)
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
RESISTOR_BOUNDARY_YOFFSET = 10  # same, at the PMOS->resistor seam in the display tile


# --- Resistor generation -------------------------------------------------
#
# Unit-based GdsPatternHighResistor cells in the RPPO family. Each
# variant is built around a fixed unit stripe (constant L and W) so
# R_unit is the same everywhere. Uniform poly spacing: every DMYPO and
# POR stripe is at the same 4-col pitch.
#
# The resistor cell is bare: poly, dummies, contacts and M1 only, no tap
# of its own. Layout (cols 0-indexed) for an N-unit cell:
#   0       : DMYPO (left dummy poly)
#   1..3    : empty (3 cols of poly pitch)
#   4       : POR stripe 1
#   5..7    : empty
#   8       : POR stripe 2          (for N >= 2)
#   ...                              (stripes at 4 + 4*i)
#   4N      : POR stripe N
#   4N+1..3 : empty
#   4N+4    : DMYPO (right dummy)
# Cell width = 4*N + 5 cols.
#
# RPPO{N}_TOP is a composite that instantiates the bare cell and calls
# addGuard to ring it, the same split jnw_tr uses between RES* and RPPO*.
# The guard has to come from addGuard rather than from abutted TAP cells:
# a tap strap butted onto the ends of the poly stripes lands inside the
# 0.48 um poly.9 spacing and clips the poly contacts below the 2.0 um
# licon.1c length.

#- 11 rows of 1.2 um is 12.0 um, which is three transistor rows exactly.
#- 12 rows gave 13.2, which is 3.3 of them, so a resistor could never
#- line up with the column beside it. With GUARD_W's 2.0 um a side the
#- guarded cell is 16.0 um, four rows, and abuts an NMOS stack.
RES_ROWS = 11
GUARD_W = 3  # guard ring width, in grid units, passed to addGuard


def _res_cell_cols(N):
    return 4 * N + 5


def _stripe_cols(N):
    return [4 + 4 * i for i in range(N)]


def _inner_range(N):
    cols = _res_cell_cols(N)
    return 0, cols - 1  # inner_start (left DMYPO) .. inner_end (right DMYPO)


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


def _m1_rows(N, mode):
    cols = _res_cell_cols(N)
    sc = _stripe_cols(N)
    inner_start, inner_end = _inner_range(N)
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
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


#- ---------------------------------------------------------------
#- The framed family: one frame, fewer connected stripes.
#-
#- RPPO4, RPPO2 and RPPO1 are all the RPPO4 outline. Only the number
#- of stripes that carry current differs; the rest stay as poly of the
#- same pitch, so the cell keeps one footprint, one guard and one
#- surrounding pattern whatever its value. That is worth more than the
#- area it costs: a resistor's neighbours are what it matches against.
#-
#- Active stripes are always an EVEN count and always adjacent, so the
#- current goes down one stripe and back up the next. An odd count
#- would leave a net direction along the poly, and any gradient along
#- that direction stops cancelling -- which is the reason a three
#- stripe tile was not used to make stacking easy.
#-
#- RPPO1 is the exception and cannot be otherwise: one unit of
#- resistance is one stripe, and one stripe has a direction. The pair
#- of stripes it does use is wired down-and-back and shorted at the
#- far end, so the current still reverses; the price is that half the
#- pair carries it.
FRAME = 4


def _framed_stripes(units):
    """Which of the frame's stripes carry current, for a given value.

    Centred in the frame, so what sits either side of the active
    stripes is the same on both sides.
    """
    if units == 4:
        return [0, 1, 2, 3]
    if units == 2:
        return [1, 2]
    if units == 1:
        #- One unit of resistance is one stripe, and one stripe has a
        #- direction: the current does not reverse, so a gradient along
        #- the poly stops cancelling. It cannot be fixed with two
        #- stripes -- in series they are 2 units, in parallel a half.
        #- The balanced form needs all four, as two series pairs in
        #- parallel, and that wants N to reach the outer two stripes
        #- while P holds the inner two, which do not both fit on the one
        #- free metal row above the poly. It needs an M2 jumper, which
        #- this family does not use yet.
        return [1]
    raise ValueError(f"no framed layout for {units} units")


def _framed_m1_rows(units):
    cols = _res_cell_cols(FRAME)
    sc = _stripe_cols(FRAME)
    act = _framed_stripes(units)
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
        if r == 0:
            if units == 4:
                row[sc[0]] = "N"
                for c in range(sc[1], sc[2] + 1):
                    row[c] = "X"
                row[sc[3]] = "P"
            elif units == 2:
                row[sc[act[0]]] = "N"
                row[sc[act[1]]] = "P"
            elif units == 1:
                row[sc[act[0]]] = "N"
        elif r in (1, 2, 3):
            for i in act:
                row[sc[i]] = "X"
        elif r in (RES_ROWS - 2, RES_ROWS - 1):
            if units == 4:
                for k in (0, 2):
                    for c in range(sc[k], sc[k + 1] + 1):
                        row[c] = "X"
            elif units == 1:
                row[sc[act[0]]] = "P"
            else:
                for c in range(sc[act[0]], sc[act[1]] + 1):
                    row[c] = "X"
        rows.append("".join(row))
    return rows


def _framed_por_rows(units):
    cols = _res_cell_cols(FRAME)
    act = set(_stripe_cols(FRAME)[i] for i in _framed_stripes(units))
    rows = ["-" * cols, "-" * cols]
    for _ in range(RES_ROWS - 2):
        row = ["-"] * cols
        for c in act:
            row[c] = "X"
        rows.append("".join(row))
    return rows


def _framed_dmypo_rows(units):
    """Edge dummies, plus every frame stripe this value does not use."""
    cols = _res_cell_cols(FRAME)
    left, right = _inner_range(FRAME)
    sc = _stripe_cols(FRAME)
    act = set(_framed_stripes(units))
    idle = [sc[i] for i in range(FRAME) if i not in act]
    rows = ["-" * cols, "-" * cols]
    for _ in range(RES_ROWS - 2):
        row = ["-"] * cols
        row[left] = "X"
        row[right] = "X"
        for c in idle:
            row[c] = "X"
        rows.append("".join(row))
    return rows


def _framed_cpoxr_rows(units):
    cols = _res_cell_cols(FRAME)
    act = [_stripe_cols(FRAME)[i] for i in _framed_stripes(units)]
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
        if r in (2, 3, RES_ROWS - 2, RES_ROWS - 1):
            for c in act:
                row[c] = "X"
        rows.append("".join(row))
    return rows


def _build_framed(name, units):
    cell = _build_resistor(name, FRAME, "S")
    cell["fillCoordinatesFromStrings"] = [
        ["POR"]   + _framed_por_rows(units),
        ["DMYPO"] + _framed_dmypo_rows(units),
        ["CPOXR"] + _framed_cpoxr_rows(units),
        ["M1"]    + _framed_m1_rows(units),
    ]
    return cell


def _build_resistor(name, N, mode):
    return {
        "name": name,
        "class": "Gds::GdsPatternHighResistor",
        "yoffset": -0.5,
        "xoffset": -0.5,
        "polyWidthAdjust": 0,
        "abstract": 0,
        #- The transistors want a 0.32 um contact pitch, which is what makes
        #- their widths match the JNW library they replace, so the global
        #- horizontalgrid is 16. The resistor stripe wants 0.36 um: below
        #- that the poly resistor fails DRC, and 0.36 x 7.2 is exactly
        #- JNWTR_RES8's unit. 16 x 1.125 = 18 puts the stripe back without
        #- touching the transistors, the same trick jnw_tr uses when it
        #- gives its RES family a horizontalGridMultiplier of its own.
        #-
        #- One row has to be tall enough that the two contact rows at each
        #- end of a stripe reach the 2.0 um licon.1c contact length, and
        #- the poly beyond them the 2.16 um li.5 extension. At the base
        #- vertical grid a row is 0.4 um and a contact 0.8 um, which is
        #- what produced two errors per stripe. x3 gives 1.2 um per row,
        #- the same row height jnw_tr's RES family lands on
        "afterNew": {
            #- 1.125, giving a 0.36 um stripe. Do not raise this to put
            #- widths on the placement unit: the stripe's width IS the
            #- pitch here -- the pattern paints one column -- so 1.25
            #- takes w from 0.36 to 0.40 and drops R_unit by 10%. Every
            #- variant is built on one fixed unit stripe precisely so
            #- R_unit does not move, and a 10% resistor shift is not a
            #- layout change. Widths land on the unit by unit count
            #- instead: cols = 4N+4, and cols x 0.36 is a multiple of 0.4
            #- when cols is a multiple of ten, so N = 4, 9, 14, 19.
            #- RPPO4 is 7.200 x 12.000, both on the unit, which is what
            #- makes it the tile to stack.
            "horizontalGridMultiplier": 1.125,
            "verticalGridMultiplier": 3,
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
            ["M1"]    + _m1_rows(N, mode),
        ],
    }


def _build_wrapper(name, inner_cell):
    """Composite wrapper that puts a guard ring around a bare resistor.

    The resistor cell itself carries no tap, the same split jnw_tr uses
    (RES* bare, RPPO* wraps it). addGuard draws a closed PTAP ring on all
    four sides at a legal distance, which is what the hand built
    TAPTOP/TAPBOT pair could not do: a full width PTAP strap butted
    straight onto the poly stripes sits inside the 0.48 um poly.9 spacing
    from poly resistor to diffusion, and it clipped the poly contacts
    below the 2.0 um licon.1c length. Those were all 16 errors per
    stacked resistor.
    """
    return {
        "name": name,
        "class": "Layout::LayoutDigitalCell",
        "boundaryIgnoreRouting": 0,
        "composite": 1,
        "meta": {"symbol": "cic/res"},
        "spice": [
            f".subckt {name} P N B",
            f"XA1 N P B {inner_cell}",
            ".ends",
        ],
        "afterPlace": {"addGuard": ["B", GUARD_W, ["PTAP"]]},
        "afterRoute": {"addPortOnRects": [["P", "M1"], ["N", "M1"]]},
        "afterPaint": {"resetOrigin": 1},
    }


# Variants by (resistor cell name, unit count, series/parallel mode).
#
# Two units is the smallest legal cell. One stripe on its own cannot make
# an RPM wide enough: the marker grows from ppolyres, and a single 0.36 um
# stripe grows to just under the 1.27 um rpm.1 minimum. From two stripes
# up the markers merge across the 1.08 um gap and the rule is met, which
# is why jnw_tr's family also starts at RES2. Widening the lone stripe
# would fix the rule but change R_unit, and every variant here is built
# on one fixed unit stripe so that R_unit stays the same.
#- Not here yet: the stacked variants. A tall resistor is the right
#- shape -- RPPO4 stacked twice is 11.2 x 28.0 against the flat RPPO8's
#- 16.96 x 16.0, same units and same R, and 28.0 is the height of the
#- NMOS column it would sit beside. What is not solved is the seam.
#- Both of a tile's terminals sit on its top row, because an even stripe
#- count brings the serpentine back to the side it left, so:
#-   stacked plain      the tile above drops its blank bottom straps on
#-                      the tile below's N and P. 1 short, 1 open, and
#-                      DRC sees neither -- metal on metal, two nets
#-   stacked, alternateGroup (mirrors every second tile)   still 1/1
#-   side by side, alternateGroup                          0 shorts, 1 open
#-   side by side + addConnectivityRoute on the link net   1 short, 0 opens
#-                      the bar spans the whole net extent and runs over
#-                      N and P of both tiles, shorting all three
#- The link wants to be pin to pin and short. addDirectedRoute with
#- XA1:P-XA2:N did not resolve. A tile with an odd stripe count would
#- put N at the top and P at the bottom and make stacking trivial, but
#- an odd count off the ten column multiple is off the placement unit --
#- 3 stripes is 5.76 um, and the counts that land are 4, 9, 14, 19.

#- The framed family: same outline, 4 / 2 / 1 units.
#- RPPO1 is not here, and cannot be built in this family. One unit of
#- resistance is one stripe; two stripes are 2 units in series and half
#- a unit in parallel, so there is no two stripe wiring that makes one.
#- And a single stripe is illegal: its RPM marker grows to just under
#- the 1.27 um rpm.1 minimum -- measured, REYATR_RPPO1_TOP failed on
#- exactly that rule, which is also why the flat family starts at two.
#- The one legal balanced form is all four stripes as two series pairs
#- in parallel, which needs N on the outer two stripes while P holds the
#- inner two. Both will not fit on the single free metal row above the
#- poly, so it wants an M2 jumper this family does not use yet.
#- (bare cell, guarded cell, units). The guarded one carries the plain
#- name because it is the one a design instantiates: it has the tap ring
#- and can stand on its own. The bare core is RES*, following the split
#- jnw_tr uses, and exists only to be wrapped.
FRAMED_VARIANTS = [("RES4", "RPPO4", 4), ("RES2", "RPPO2", 2)]

#- No series chain cell here, and on purpose. Stacking whole guarded
#- tiles is the right way to build a bigger resistor -- each keeps its
#- own ring so nothing collides, unlike bare tiles, whose blank bottom
#- straps land on the terminals below -- but the chain does not belong
#- in the library. Measured, as a library cell it needs two things the
#- library cannot know:
#-   the link between tiles has to hop each guard. On M1 it goes
#-   through one: B shorted to N and to the link net. On M2 it clears
#-   the guard but a plain vertical runs the full height of the net's
#-   extent and grazes the next terminal, N shorted to the link.
#-   the guards do not tie themselves: B comes out split, one component
#-   per tile.
#- Both are the parent's job and the parent has the tools -- a named
#- channel for the link, addPowerGuardConnection for the rings -- the
#- same division as transistors, where the library ships devices and
#- the design stacks and connects them.

#- The flat family (RPPO8, RPPO16 -- one row of many stripes) is gone.
#- Their widths never landed on the placement unit, 12.960 and 24.480
#- against a 0.4 um step, and the shape is wrong anyway: short and wide
#- beside device columns that are tall and narrow. A design that wants
#- eight units stacks two RPPO4.

def write_resistors():
    cells = []
    # 1. Resistor cells
    for bare, top, units in FRAMED_VARIANTS:
        cells.append(_build_framed(bare, units))
        cells.append(_build_wrapper(top, bare))
    with open(RES_OUT_PATH, "w") as f:
        json.dump({"cells": cells}, f, indent=2)


def resistor_wrapper_names():
    return [top for _bare, top, _units in FRAMED_VARIANTS]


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
    #- Every resistor carries its own guard ring, so a guard meets a guard
    #- at each seam and the two sit inside the 0.17 um li.3 spacing. Each
    #- resistor gets the gap, not only the first: the seam against the
    #- transistor row above is no different from the seams between them
    for wrapper in resistor_wrapper_names():
        i += 1
        instances.append(f"x{i} P{i} N{i} B {wrapper} yoffset={RESISTOR_BOUNDARY_YOFFSET}")
    return {
        "name": "TOP",
        "spice": [".subckt TOP B", *instances, ".ends"],
    }


def main():
    abstract_cells = load_abstract_cells()

    cells_out = []
    cells_list = []  # matches the previous cells.json (only *1F2 and *5F0)

    # One TAPTOP and one TAPBOT per transistor type and contact count.
    # The shape is the same for every contact count of a type -- the
    # cells are uniform width -- but the name has to be the one cicpy
    # derives from the device, see tap_name(). PMOS tap is NTAP/NTAPC
    # inside NWELL; NMOS tap is PTAP/PTAPC inside PSUB.
    for t in TYPES:
        for c in CONTACTS:
            for is_top in (False, True):
                cells_out.append(
                    build_shared_tap(t, is_top, abstract_cells, tap_name(t, c, is_top), c)
                )

    for t in TYPES:
        for c in CONTACTS:
            base = f"{t}CH_{c}C"
            for suffix, intermediate, base_pattern, extra_layers in variants_for_type(t):
                name = variant_name(base, suffix)
                cell = build_concrete(name, c, c, abstract_cells, base_pattern, intermediate, extra_layers)
                cells_out.append(cell)
                diode = build_diode(cell)
                if diode is not None:
                    cells_out.append(diode)
            cells_out.append(top_spice(base, t, c))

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
