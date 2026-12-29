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
from fractions import Fraction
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


#- The brick grid. A column is tap + N device rows + tap. With the
#- 2.4 um tap that is 4N + 4.8, which is 1.2 rows of overhead and can
#- never equal a cap bank (8M): N = 2M - 1.2 has no solution. A 2.0 um
#- tap makes the overhead exactly ONE device row, so a column of an odd
#- number of devices is 4(N + 1) = 8, 16, 24, 32 -- a whole number of
#- caps, and every block lands on a square BRICK_UM grid.
#-
#- The short tap is a second cell beside the 2.4 um one, never a
#- replacement: every design that exists was placed on the 2.4 tap and
#- must regenerate unchanged. It is the same pattern with one of the two
#- empty outer rows dropped, so the strap, the contacts and the wall rows
#- that merge with the device are untouched. What is left of the empty
#- rows puts the straps of two stacked columns 0.400 apart, where the
#- 2.4 um pair leaves 1.200.
BRICK_UM = 8.0
TAP_SHORT_H_UM = 2.0
SHORT_TAP_SUFFIX = "S"


def tap_name(t, c, is_top, short=False):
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
    return f"{t}CH_{c}CTAP{'TOP' if is_top else 'BOT'}{SHORT_TAP_SUFFIX if short else ''}"


def build_shared_tap(t, is_top, abstract_cells, name, c=None, short=False):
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
    if short:
        layers = [_drop_outer_row(le, is_top, name) for le in layers]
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


def _drop_outer_row(entry, is_top, name):
    """One layer of a tap pattern without its outermost row.

    The strings run top to bottom, and the outer edge of a tap is the
    one away from the devices: the last string of a TAPBOT, the first of
    a TAPTOP. A pattern of R strings is R - 1 rows tall because the
    first and the last straddle the box edge, so 7 strings is 2.4 um and
    6 is 2.0.

    Raises if the row is not empty. Dropping paint would not shrink the
    tap, it would cut the strap, and nothing downstream would say so.
    """
    rows = entry[1:]
    want = round(TAP_SHORT_H_UM / GRID_UM) + 1
    if len(rows) != want + 1:
        raise ValueError(
            f"{name}: {entry[0]} has {len(rows)} rows, expected {want + 1} "
            f"to shorten to {TAP_SHORT_H_UM} um")
    outer = rows[0] if is_top else rows[-1]
    if set(outer) != {"-"}:
        raise ValueError(
            f"{name}: outer row of {entry[0]} is {outer!r}, not empty")
    kept = rows[1:] if is_top else rows[:-1]
    return [entry[0]] + kept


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


#- Columns between neighbouring poly lines. The stripe WIDTH is fixed
#- at one column (0.36) and sets R_unit; this is only the space between
#- stripes, so it can move without touching the resistance. 4 was the
#- original everywhere. RES4 uses 3: at 4 its box is 7.200 and a framed
#- cell needs 7.200 + 2 x 0.96 = 9.120, which overflows an 8.000 column
#- by 1.120 and forces the frame to two columns -- doubling the width
#- for double the units and buying exactly nothing (83.2 um2/unit
#- either way, measured). At 3 the box is 5.400, the frame is one
#- column with 1.300 walls, and four units cost 41.6 um2/unit.
#- The gap goes 1.08 -> 0.72, which merges the RPM marker MORE easily
#- than before (rpm.1 is met by the markers merging across the gap) and
#- is far above any poly spacing rule.
RES_PITCH = 4


#- Two ways to lay the pitch axis out.
#-
#- "tile" is the standalone cell: an edge dummy at each end, so the
#-        outermost real stripe sees poly on both sides and the cell can
#-        stand on its own. cols = (N+1)P+1, stripes at P, 2P .. NP.
#-
#- "row"  is the stackable one, and it is the transistor's own trick.
#-        A pattern column straddles the box edge -- measured, RES2's
#-        poly runs -0.180..4.500 around a 0..4.320 box -- so whatever
#-        sits in column 0 of one cell COINCIDES with column cols-1 of
#-        the cell below it. Put the stripes at half-pitch offsets and
#-        leave those two straddling columns empty, and the pitch runs
#-        unbroken through the seam: the last stripe is P/2 below the
#-        boundary and the next cell's first is P/2 above it. No edge
#-        dummy is needed at an internal seam because the neighbour IS
#-        the neighbouring stripe -- exactly why a transistor row needs
#-        no dummy against the row above. cols = NP+1, stripes at
#-        P/2, 3P/2 .. Only the two ENDS of a column need dummies, and
#-        those belong to the cap, not to every row.
#-
#- The half-pitch offset needs P even, so a stackable row is at pitch 4
#- (gap 1.08, the pitch RES2 is already proven clean at) and not at 3.
def _res_cell_cols(N, P=None, form="tile"):
    P = RES_PITCH if P is None else P
    return (N * P + 1) if form == "row" else (N + 1) * P + 1


def _stripe_cols(N, P=None, form="tile"):
    P = RES_PITCH if P is None else P
    if form == "row":
        if P % 2:
            raise ValueError(f"a stackable row needs an even pitch, got {P}")
        return [P // 2 + P * i for i in range(N)]
    return [P * (i + 1) for i in range(N)]


def _inner_range(N, P=None):
    cols = _res_cell_cols(N, P)
    return 0, cols - 1  # inner_start (left DMYPO) .. inner_end (right DMYPO)


def _por_rows(N, P=None, form="tile"):
    cols = _res_cell_cols(N, P, form)
    rows = ["-" * cols, "-" * cols]
    for _ in range(RES_ROWS - 2):
        row = ["-"] * cols
        for sc in _stripe_cols(N, P, form):
            row[sc] = "X"
        rows.append("".join(row))
    return rows


def _dmypo_rows(N, P=None, form="tile"):
    cols = _res_cell_cols(N, P, form)
    #- a stackable row carries no edge dummy: its neighbour above and
    #- below IS a stripe. The dummies belong to the column caps.
    if form == "row":
        return ["-" * cols] * RES_ROWS
    left, right = _inner_range(N, P)
    rows = ["-" * cols, "-" * cols]
    for _ in range(RES_ROWS - 2):
        row = ["-"] * cols
        row[left] = "X"
        row[right] = "X"
        rows.append("".join(row))
    return rows


def _cpoxr_rows(N, P=None, form="tile"):
    cols = _res_cell_cols(N, P, form)
    rows = []
    for r in range(RES_ROWS):
        row = ["-"] * cols
        if r in (2, 3, RES_ROWS - 2, RES_ROWS - 1):
            for sc in _stripe_cols(N, P, form):
                row[sc] = "X"
        rows.append("".join(row))
    return rows


def _m1_rows(N, mode, P=None, form="tile"):
    cols = _res_cell_cols(N, P, form)
    sc = _stripe_cols(N, P, form)
    #- mode "S" indexes stripes only, never the dummies, so it is the
    #- one that works unchanged in row form
    inner_start, inner_end = (0, cols - 1) if form == "row" else _inner_range(N, P)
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


def _build_resistor(name, N, mode, P=None, form="tile"):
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
            ["POR"]   + _por_rows(N, P, form),
            ["DMYPO"] + _dmypo_rows(N, P, form),
            ["CPOXR"] + _cpoxr_rows(N, P, form),
            ["M1"]    + _m1_rows(N, mode, P, form),
        ],
    }


#- ---------------------------------------------------------------
#- The horizontal resistor: the same cell, transposed.
#-
#- Drawn vertically the stripe PITCH is horizontal (0.36 per stripe, so
#- unit count grows the width) and the stripe LENGTH is vertical. That
#- puts the growth axis on the coarser of the two: a frame is 8.000 wide
#- (one 11C column) but only 4.000 per device row, so units are cheaper
#- to add vertically than horizontally.
#-
#- Turning the cell 90 degrees swaps them. It is a true transpose, not a
#- redraw: the pattern strings are transposed and the two grid
#- multipliers exchanged, so every dimension in the cell is preserved
#- exactly and R_unit cannot move.
#-
#-      vertical            horizontal
#-      col 0.32 x 1.125 = 0.360   ->  row 0.40 x 0.9   = 0.360   (W)
#-      row 0.40 x 3     = 1.200   ->  col 0.32 x 3.75  = 1.200   (L)
#-
#- Both multipliers are doubles in ciccreator (patterntile.h:329), so
#- 0.9 and 3.75 are legal; 0.9 x 0.4 and 3.75 x 0.32 are exact. The
#- measured invariant this has to hold is ppolyres 10.800 x 0.360 -- 30
#- squares -- read off REYATR_RES2.mag, and a transpose preserves it by
#- construction rather than by arithmetic.
#-
#- The enclosure rectangle transposes too. ciccreator takes "height" as
#- the mirror of "width" (patterntile.cpp:759), so [0,2,"width",6]
#- becomes [2,0,6,"height"].
HRES_H_MULT = 3.75              # 0.32 x 3.75 = 1.200, the old row height
HRES_V_MULT = 0.9               # 0.40 x 0.9  = 0.360, the old stripe pitch

#- ---------------------------------------------------------------
#- Landing a resistor row ON the transistor grid.
#-
#- A pure transpose keeps R_unit but leaves the row 2.880 tall, so a
#- column of them only lands on the 0.4 placement unit every fifth row.
#- Once the stripe WIDTH is allowed to move -- and only the width, the
#- length axis is untouched -- the row can be made exactly one device
#- row instead, and then a resistor column IS a transistor column.
#-
#- The row is N stripes at pitch P rows of height h, so N x P x h must
#- be 4.000. Three things constrain the choice:
#-   N even    an odd stripe count leaves a net current direction along
#-             the poly and any gradient along it stops cancelling.
#-             This is a matching property, not a dimensional one, so it
#-             is not up for trade.
#-   W >= 0.36 below that the poly resistor fails DRC.
#-   h on grid h is verticalgrid x a double, so h is free, but keeping
#-             the multiplier simple keeps the cell readable.
#- N=4, P=2, h=0.500 is the fit: four units in a 4.000 row, W and gap
#- both 0.500, multiplier 1.25. N=5/h=0.400 would give a multiplier of
#- exactly 1 but an odd stripe count; N=8 needs W=0.250 and fails the
#- width rule.
#-
#- The price is the stripe width, 0.360 -> 0.500, so a unit is 10.800 /
#- 0.500 = 21.6 squares against the vertical family's 30. R_unit moves;
#- the horizontal family is its own family, not a drop-in for RPPO*.
#- The row sits on the DEVICE's own vertical grid: 11 rows of 0.400,
#- box 4.000, which is what lets its guard be the transistor's guard
#- verbatim -- including the contacts. Measured on REYATR_NCH_11C5F0,
#- a device's ptapc is x -0.160..0.160, y 1.000..3.000 in five 0.400
#- slices (rows 3..7). On the 0.500 grid this cell used to be on, that
#- span is unreachable: it would need to start at row 2.5. The contacts
#- then only partially overlapped the device's and DRC fired down the
#- whole seam. On 0.400 they coincide exactly, by construction.
#-
#- The price is the pitch, and it decides the dummies. For a uniform
#- array the pitch is 4.000/n and must be a multiple of 0.400, so n is
#- 10, 5, 2 or 1. n=5 (pitch 0.800) leaves a 0.400 gap between a
#- resistor and its neighbour and fails poly.9, which wants 0.48 from
#- ppolyres to poly -- measured, 12 errors. n=2 (pitch 2.000) leaves
#- 1.600 and is comfortably legal.
#-
#- So there are two stripes to a row and NO dummy inside it, which is
#- how the transistors do it too: an interior device's neighbour is the
#- next device, and only the two ENDS of a stack need dummies. Stacked,
#- every stripe here sees another stripe at 2.000 on both sides through
#- the seam; only the top and bottom of the whole column are exposed,
#- and those are the caps' job, not every row's.
HROW_ROWS = 11                  # BULK_WALL_ROWS: the device's row count
HROW_LINE_ROWS = (1, 3, 5, 7, 9)
#- Four poly lines to a row; the middle two are the resistor, the outer
#- two are dummies. Two in series is the smallest unit with no net
#- current direction along the poly, and a dummy each side gives both
#- real stripes the same flank.
HROW_ACTIVE = (1, 2)            # the adjacent middle pair
HROW_V_MULT = 1                 # the base 0.400 grid, same as a device
HROW_H_UM = 4.0                 # what the row must come out at

#- The frame around a horizontal row has to hold the stripe LENGTH, and
#- the length is what a transpose put on the wide axis: the row draws
#- 14.080 across. A frame is (14 + C) x 0.32 and lands on the 0.4
#- placement unit only when (14 + C) is a multiple of five, and it must
#- clear the drawn cell by the 0.680 a device column leaves between its
#- drawn edge and its box -- measured, RES4 draws 6.640 inside an 8.000
#- frame. So the frame must be at least 14.080 + 2 x 0.680 = 15.440,
#- and C = 36 (50 x 0.32 = 16.000) is the first count that reaches it.
#- C = 31 gives 14.400 and is too narrow.
#-
#- 36 is far past the devices' ceiling of 11, and that is fine: 11 is
#- the ceiling because it is the widest DEVICE worth having, not a limit
#- in expand_row. The tap and the wall are pattern cells and widen the
#- same way at any count.
HROW_FRAME_C = 36
HROW_FRAME_W_UM = 16.0


def _transpose(rows):
    """Transpose a list of equal-length pattern strings."""
    if not rows:
        return rows
    w = len(rows[0])
    for r in rows:
        if len(r) != w:
            raise ValueError(f"ragged pattern: {w} vs {len(r)}")
    return ["".join(r[c] for r in rows) for c in range(w)]


def _build_hres(name, N, mode, P=None, form="tile", vmult=None):
    """The vertical resistor, turned 90 degrees.

    Built from the SAME row builders as _build_resistor and then
    transposed, so the two cells can never drift apart: a change to a
    stripe, a contact or a dummy lands in both.
    """
    cell = _build_resistor(name, N, mode, P, form)
    cell["afterNew"] = {
        "horizontalGridMultiplier": HRES_H_MULT,
        "verticalGridMultiplier": HRES_V_MULT if vmult is None else vmult,
    }
    #- the OP window, transposed: rows 2..7 of the length axis become
    #- columns 2..7 of it, and "width" becomes "height"
    cell["beforePlace"] = {
        "addEnclosuresByRectangle": [
            ["PO", [2, 0, 6, "height"], ["OP"]],
            ["PO", ["self"], ["PWT"]],
        ]
    }
    cell["fillCoordinatesFromStrings"] = [
        [entry[0]] + _transpose(entry[1:])
        for entry in cell["fillCoordinatesFromStrings"]
    ]
    return cell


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
#- (bare, framed, units, stripe pitch in columns). RES4 is at 3 so
#- its box is 5.400 and the frame is ONE column; see RES_PITCH.
FRAMED_VARIANTS = [("RES4", "RPPO4", 4, 3), ("RES2", "RPPO2", 2, 4)]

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

#- ---------------------------------------------------------------
#- The unit resistor and its frame.
#-
#- RES2 is two stripes and two edge dummies: 4N+4 = 12 box columns of
#- 0.36, so 4.320 x 12.000. The frame around it is 8.000 x 16.800 --
#- exactly an 11C transistor column wide and three device rows tall
#- (2.4 + 12.0 + 2.4), both on the 0.4 um placement unit, and it needs
#- no tap width outside the existing 2..11 range.
#-
#- The frame is what buys the guard OVERHANG. A transistor's guard
#- sticks out past its box, which is what makes two abutted columns
#- merge their rings instead of merely touching; a resistor drawn at
#- its own 0.36 pitch cannot do that, so it needed its own column and
#- a gap. Inside the frame the ring reaches the box edge on all four
#- sides, so the resistor column abuts a device column like any other.
#-
#- Getting there needs ONE thing addGuard cannot do on its own: it is
#- isotropic. layoutcell.cpp:684 sets both xenc and yenc from
#- verticalgrid, so one call cannot give the 1.84 wall the width wants
#- and the 2.40 wall the height wants. The fix is not a container --
#- it is to pad the bare cell's BOX before guarding it. A PR rectangle
#- (number 0, datatype 20, no material -- it paints nothing) 0.56 um
#- proud of the poly top and bottom takes the rect addGuard measures
#- from 4.320 x 12.000 to 4.320 x 13.120, and one symmetric guard then
#- lands both dimensions at once:
#-      4.320 + 2 x 1.84 = 8.000     13.120 + 2 x 1.84 = 16.800
#- Because the guard stays symmetric the resistor is centred by
#- construction, with no instance offset to keep on the 5 nm grid.
#-
#- 1.84 is not reachable by centring the resistor in the frame any
#- other way, and no change to the resistor's SIZE reaches it either:
#- the box is 0.36c and the frame 0.32 columns, so centring needs
#- 0.36c = 8.00 - 0.64m, i.e. c = 8 or 24 (mod 16) -- 2.88 um, which
#- is one stripe and fails rpm.1, or 8.64 um, which is wider than the
#- frame. Nothing in between. And the pitch cannot move to close the
#- gap: on this cell the stripe pitch IS the stripe width, so 0.36 ->
#- 0.40 drops R_unit 10% (shipped once, reverted in ca99334) and
#- anything under 0.36 fails DRC.
FRAME_W_UM = 8.0
FRAME_H_UM = 16.8
UNIT_UNITS = 2                  # stripes in the unit resistor
GUARD_RING_UM = 0.8             # metal the ring adds outside addGuard's enclosure
UM = 10000                      # cic works in 0.1 nm


def _unit_frame_geometry():
    """(guard multiplier, PR spacer rect) for the unit resistor's frame.

    Derived, not tabulated, so the frame follows the cell if the stripe
    count or the placement unit ever moves. Raises rather than rounding:
    a wall that is not a whole number of 0.4 um verticalgrid steps would
    silently land the frame off the placement unit.
    """
    #- exact arithmetic throughout: these are quarter-nanometre
    #- quantities and binary floats do not represent 0.36 or 1.84, so a
    #- float grid check fails on its own rounding rather than on a real
    #- geometry error
    F = Fraction
    w = _res_cell_cols(UNIT_UNITS) - 1                  # box columns
    res_w = w * F(32, 100) * F(1125, 1000)              # stripe pitch, um
    res_h = (RES_ROWS - 1) * F(4, 10) * 3               # row height x rows, um

    wall_x = (F(FRAME_W_UM).limit_denominator(1000) - res_w) / 2
    enc = wall_x - F(GUARD_RING_UM).limit_denominator(1000)
    mult = enc / F(4, 10)                               # addGuard: enc = verticalgrid * mult

    #- the height the guard needs to measure from, and the pad that gets
    #- it there. The pad is what the PR rectangle exists for.
    inner_h = F(FRAME_H_UM).limit_denominator(1000) - 2 * wall_x
    pad = (inner_h - res_h) / 2
    if pad < 0:
        raise ValueError(f"frame {FRAME_H_UM} too short for a {res_h} resistor")
    #- everything must land on the 5 nm database grid
    for label, v in (("wall", wall_x), ("enc", enc), ("pad", pad)):
        if (v * 2000).denominator != 1:
            raise ValueError(f"{label} {float(v)} um is off the 5 nm grid")
    spacer = ["PR", 0, -int(pad * UM), int(res_w * UM), int(inner_h * UM), ""]
    return float(mult), spacer


#- The frame's side walls are the transistor's B section and nothing
#- else. addGuard cannot draw them: it insets its ring from the rect it
#- measures, so its M1 stops 0.08 short of the box while a device's
#- reaches 0.48 PAST it -- measured, NCH_11C5F0 ptap and locali both run
#- -0.480 .. 8.480 against an 8.000 box. Two abutted devices therefore
#- interpenetrate by 0.96 and become one ring; an addGuard ring can only
#- ever touch, and two of them stand 0.16 apart, under the 0.17 li.3
#- minimum. That was the whole "touch, never merge" problem, and moving
#- it from the resistor's 0.36 pitch to the frame's 0.32 did not fix it.
#-
#- So the wall is built from BULKN's own edge columns at the device's
#- own offsets -- xoffset -1.5, widthoffset -2 -- which is what produces
#- the overhang. Nothing here is a new number: the 3-column PTAP/M1 run,
#- the PTAPC at column 1, and the PWT enclosure are the device's, and
#- the wall inherits the overhang by construction rather than by being
#- told what it should be.
BULK_WALL_ROWS = 11             # BULKN's row count, one device row tall
#- The rows of a device that have a contact in the guard ring: every
#- second one, so 0.8 um apart. That is the distance between two gates
#- in rey_tr, whose cells have their ring contacts there too. Two
#- subcells may only share a contact that is the same in both, so a
#- logic column can stand on the guard ring of a transistor column.
RING_CONTACT_ROWS = (3, 5, 7)
#- 11C, because 11C is 8.000 um -- the frame has to be exactly as wide
#- as the device column it abuts, and 11 is the contact count that puts
#- a device on the placement unit.
_UNIT_WALL_C = 11
#- device rows of wall between the two taps. 4, not the 3 the outline
#- was first drawn for -- see _build_unit_wrapper for the measurement
#- that forced it.
_UNIT_WALL_ROWS = 4
TAP_H_UM = 2.4
DEV_H_UM = 4.0


def _FRAME_H():
    return 2 * TAP_H_UM + _UNIT_WALL_ROWS * DEV_H_UM


def build_bulk_wall(name, c):
    """One device row of a transistor's bulk ring, with no transistor in it.

    The middle is left empty for the resistor to sit in. Widths go
    through expand_row, the same path the devices and their taps take,
    so an 11C wall is exactly as wide as an 11C device.
    """
    edge = "xxx" + "-" * (BASE_WIDTH - 6) + "xxx"
    blank = "-" * BASE_WIDTH
    #- PTAPC where BULKN puts it: column 1 and its mirror, on the rows
    #- that carry contacts rather than every row
    con = "-x" + "-" * (BASE_WIDTH - 4) + "x-"
    ptapc = [con if r in RING_CONTACT_ROWS else blank
             for r in range(BULK_WALL_ROWS)]

    layers = [
        expand_layer(["PTAP"]  + [edge] * BULK_WALL_ROWS, c, c),
        expand_layer(["M1"]    + [edge] * BULK_WALL_ROWS, c, c),
        expand_layer(["PTAPC"] + ptapc, c, c),
    ]
    _mark_body_port(layers)
    return {
        "name": name,
        "class": "cIcCore::PatternTile",
        "abstract": 0,
        #- the device's offsets verbatim; these are the overhang
        "yoffset": -0.5,
        "xoffset": -1.5,
        "widthoffset": -2,
        "beforePlace": {"addEnclosuresByRectangle": [["PTAP", ["self"], ["PWT"]]]},
        "fillCoordinatesFromStrings": layers,
    }


def _build_unit_wrapper(name, inner_cell, units, pitch):
    """The unit resistor's frame: PR spacer, then one symmetric guard.

    Unlike _build_wrapper this does not take a guard width in grid
    units -- the width is solved from the target outline so the frame
    stays 8.000 x 16.800 whatever the cell inside it measures.
    """
    #- The frame is the device column's own bulk ring, reassembled: the
    #- 11C tap cells cap it top and bottom, three wall rows carry the
    #- sides. Every piece is a device piece at the device's width, so
    #- the frame merges with a device column because it IS one, minus
    #- the transistors.
    #-
    #-   NCH_11CTAPBOT   2.400
    #-   RESWALL x 3    12.000   the resistor sits in the hole
    #-   NCH_11CTAPTOP   2.400
    #-                  ------
    #-                  16.800
    #-
    #- One name prefix for every instance, and that is load bearing.
    #- ciccreator takes the placement group from the leading non digit
    #- run of the instance name (subcktinstance.cpp:24), so XA1..XA6
    #- stack in one column while XR1/XM1 would start a second one
    #- beside it -- which is exactly what happened the first time.
    wall = f"{_UNIT_WALL_C}CWALL"
    tap_bot = tap_name("N", _UNIT_WALL_C, is_top=False)
    tap_top = tap_name("N", _UNIT_WALL_C, is_top=True)
    walls = [f"XA{i + 2} {wall}" for i in range(_UNIT_WALL_ROWS)]
    #- the resistor's box is 12.000 but it DRAWS 14.080: the OP and PWT
    #- enclosures stand 1.04 proud of the poly at each end. A real
    #- device tap fills 2.0 of its 2.4 (ptap 0.60..2.60), so a three row
    #- frame leaves 11.60 of clear height for a 14.08 cell and the poly
    #- lands in the tap's diffusion -- measured, 4 x poly.5 at y 1.745
    #- and, through that same contact, N and P shorted together. Four
    #- rows is the first height that fits, and it is still on the unit
    #- and still exactly a device column: 2.4 + 4 x 4.0 + 2.4.
    res_y = (_FRAME_H() - 12.0) / 2
    yoff = round((res_y - _FRAME_H()) / 0.4)
    #- centre the resistor in the frame. Derived from the cell that is
    #- actually inside, not tabulated: RES2 is 4.320 and wants 5.75
    #- columns, RES4 at pitch 3 is 5.400 and wants 4.0625. xoffset is a
    #- float times horizontalgrid, so a fraction of a column is exact
    #- so long as it lands on 5 nm -- both do (368/64 and 260/64).
    F = Fraction
    res_w = _res_cell_cols(units, pitch) - 1
    res_w = res_w * F(36, 100)
    xoff = (F(FRAME_W_UM).limit_denominator(1000) - res_w) / 2 / F(32, 100)
    if (xoff * 64).denominator != 1:
        raise ValueError(f"xoffset {float(xoff)} columns is off the 5 nm grid")
    wall = (F(FRAME_W_UM).limit_denominator(1000) - res_w) / 2
    if wall < F(96, 100):
        raise ValueError(
            f"{float(res_w)} wide resistor leaves a {float(wall)} wall, "
            f"under the 0.96 a device ring needs")
    xoff = float(xoff)
    #- the resistor is placed, not guarded around: 1.84 um in from the
    #- left wall centres 4.32 in 8.00 exactly. xoffset is a float times
    #- horizontalgrid (layoutcell.py:1258), so 5.75 columns is 1.84 um
    #- on the nose and lands on the 5 nm grid; it does not have to be a
    #- whole column. Vertically the cursor is at the top of the frame
    #- when the resistor is placed, so it comes back down by 36 steps
    #- of 0.4 to sit on the bottom tap.
    return {
        "name": name,
        "class": "Layout::LayoutDigitalCell",
        "boundaryIgnoreRouting": 0,
        "composite": 1,
        "meta": {"symbol": "cic/res"},
        "spice": [
            f".subckt {name} P N B",
            f"XA1 {tap_bot}",
            *walls,
            f"XA{_UNIT_WALL_ROWS + 2} {tap_top}",
            f"XA{_UNIT_WALL_ROWS + 3} N P B {inner_cell} "
            f"xoffset={xoff} yoffset={yoff}",
            ".ends",
        ],
        "afterRoute": {"addPortOnRects": [["P", "M1"], ["N", "M1"]]},
        "afterPaint": {"resetOrigin": 1},
    }


def write_resistors(abstract_cells=None):
    cells = []
    #- the frame's side wall, ahead of anything that instantiates it
    cells.append(build_bulk_wall(f"{_UNIT_WALL_C}CWALL", _UNIT_WALL_C))
    # 1. Resistor cells
    #- Both variants are real cells now -- RES2 two stripes, RES4 four --
    #- each in its own one column frame. The old shared four stripe
    #- outline with idle stripes is gone: a value is a stripe count, not
    #- a wiring option on one footprint.
    for bare, top, units, pitch in FRAMED_VARIANTS:
        cells.append(_build_resistor(bare, units, "S", pitch))
        cells.append(_build_unit_wrapper(top, bare, units, pitch))
    #- the row must be exactly a device row, its stripes must be legal
    #- and its pitch must survive an abutted seam. Checked, not assumed:
    #- every one of these has been violated at some point in getting
    #- here, and each time it was silent.
    h = HROW_V_MULT * GRID_UM
    row_h = (HROW_ROWS - 1) * h
    if abs(row_h - HROW_H_UM) > 1e-9:
        raise ValueError(
            f"resistor row is {row_h} um, not the {HROW_H_UM} device row")
    if len(HROW_ACTIVE) % 2:
        raise ValueError("an odd active count leaves a net current direction")
    if h < 0.36:
        raise ValueError(f"stripe width {h} under the 0.36 minimum")
    lp = [b - a for a, b in zip(HROW_LINE_ROWS, HROW_LINE_ROWS[1:])]
    seam = HROW_LINE_ROWS[0] + (HROW_ROWS - 1) - HROW_LINE_ROWS[-1]
    if len(set(lp)) != 1 or seam != lp[0]:
        raise ValueError(
            f"poly pitch {lp} breaks at the seam ({seam}) -- stacked rows "
            f"would not present a uniform array")
    if abstract_cells is not None:
        cells.extend(_build_hrow_frame(abstract_cells))
    cells.extend(_build_abut_tests())
    with open(RES_OUT_PATH, "w") as f:
        json.dump({"cells": cells}, f, indent=2)


#- Column layout of the unified row, 50 base columns (36C = 16.000):
#-   0..2    ring edge: PTAP + M1, PTAPC at column 1
#-   8..15   left contact / strap band
#-   16..33  bare stripe
#-   34..41  right contact / strap band
#-   47..49  ring edge, mirrored
#- The stripe spans 8..41, so L = 34 x 0.32 = 10.880 -- within a whisker
#- of the vertical family's 10.800, which is not required but keeps the
#- two comparable. A contact band is 8 x 0.32 = 2.56, over the 2.0 um
#- licon.1c length. The straps stay 5 columns clear of the ring, so B
#- never comes near the resistor's M1.
#- The OP rectangle is a MEASUREMENT, not geometry -- OP has an empty
#- alias so it paints nothing, and PatternHighResistor reads the
#- resistor's SPICE length off it. Two constants turn "the length we
#- want" into a window:
#-   the enclosure grows the rectangle by a fixed 5 columns (1.60 um)
#-   before the length is read. Measured: an 18 column window reports
#-   7.36, which is 23 columns.
#-   magic extracts the body between the LICON edges, half a licon
#-   enclosure (0.08) past the contact band at each end.
#- Setting the window from the length, rather than reading a length off
#- whatever window looked reasonable, is what makes the netlist agree
#- with the extractor: before this the CDL said 12.48 against magic's
#- 5.92, a 71% property error.
HROW_OP_GROWTH_COLS = 5
HROW_LICON_INSET_UM = 0.08
HROW_RING = 3                   # ring edge columns each side
#- Stretched, and centred. The ring occupies columns 0..2 and 50..52,
#- so 3..49 is free; the poly used to sit at 8..41, which is neither
#- centred (it left 5 columns one side and 8 the other) nor as long as
#- it could be. 6..46 is symmetric about column 26 and leaves 3 columns
#- of clearance to each ring, comfortably over the 0.48 poly.9 needs.
#- Length is what buys area here: the contact bands are fixed overhead,
#- so every column added to the body is free resistance.
HROW_C0, HROW_C1 = 6, 13        # left contact band
HROW_C2, HROW_C3 = 39, 46       # right contact band


def _hrow_op_cols():
    """Width of the OP measurement window, in pattern columns.

    Solved from the length magic will extract, so the two agree. Raises
    rather than rounding: a window off the 5 nm grid would move the
    netlist's resistance silently.
    """
    F = Fraction
    col = F(32, 100)
    gap = (HROW_C2 - HROW_C1 - 1) * col                  # poly between bands
    length = gap + 2 * F(HROW_LICON_INSET_UM).limit_denominator(1000)
    cols = length / col - HROW_OP_GROWTH_COLS
    if (cols * col * 2000).denominator != 1:
        raise ValueError(f"OP window {float(cols)} columns is off the 5 nm grid")
    return float(cols)


def _build_hrow_unified(name):
    """A resistor row that carries its own guard, so it stacks like a device.

    The offsets are gone, and that is the point. A transistor column is
    tap, device, device, ..., tap with no instance offsets anywhere,
    because every device cell carries its own slice of the bulk ring at
    its own edges. This cell does the same: the ring columns and the
    resistor stripes are ONE pattern, so a resistor column is written
    exactly like a transistor column and the placer needs no help.

    Getting there means putting both on one grid:
      horizontal  multiplier 1, the base 0.32 column, so the cell is 50
                  columns = 16.000 = 36C, the same width the ring cells
                  come out at.
      vertical    multiplier 1.25, a 0.500 row, so 9 rows is a 4.000
                  device row AND the stripe width and gap are both
                  0.500 with the pitch uniform through an abutted seam.

    Four poly lines, of which the middle TWO are the resistor and the
    outer two are dummies. Two in series is the smallest honest unit:
    the current goes down one stripe and back up the next, so any
    gradient along the poly cancels, which a single stripe cannot do.
    The dummies sit on the outside, one each side, so both real stripes
    see poly at the same pitch on both flanks -- and because the rows
    abut, a dummy at the top of one row pairs with the dummy at the
    bottom of the next, leaving the array uniform all the way up.
    """
    W = 17 + HROW_FRAME_C               # 53 columns, as expand_row produces
    rows = HROW_ROWS                    # 11, the device's own row count
    line_rows = list(HROW_LINE_ROWS)
    active = [line_rows[i] for i in HROW_ACTIVE]
    dummy = [r for r in line_rows if r not in active]

    def blank():
        return ["-"] * W

    def ring(row, ch="x"):
        for c in range(HROW_RING):
            row[c] = ch
            row[W - 1 - c] = ch
        return row

    def band(row, a, b, ch="X"):
        for c in range(a, b + 1):
            row[c] = ch
        return row

    ptap, m1, ptapc, por, cpoxr, dmypo = [], [], [], [], [], []
    for r in range(rows):
        #- the ring runs on EVERY row, including the two that straddle
        #- the seam, or an abutted column would have a broken guard
        ptap.append("".join(ring(blank())))
        #- The device's contact rows, verbatim: columns 1 and W-2 on
        #- RING_CONTACT_ROWS -- identical to REYATR_NCH_11C5F0's, so an
        #- abutted device's contact and this one COINCIDE rather than
        #- partially overlap, which is the only way the rule allows two
        #- subcells to share a contact column.
        ptapc.append("".join(
            [("x" if c in (1, W - 2) else "-") for c in range(W)]
            if r in RING_CONTACT_ROWS else blank()))
        pr, cp, dm = blank(), blank(), blank()
        mr = ring(blank())
        if r in active:
            i = active.index(r)
            band(pr, HROW_C0, HROW_C3)
            band(cp, HROW_C0, HROW_C1)
            band(cp, HROW_C2, HROW_C3)
            band(mr, HROW_C0, HROW_C1)
            band(mr, HROW_C2, HROW_C3)
            mr[HROW_C0] = "N" if i == 0 else "P"
        elif r in dummy:
            #- The dummies are ppolyres, not plain poly, and that is
            #- what makes the 0.800 pitch legal: poly.9 is a spacing
            #- from a poly RESISTOR to POLY, so a plain poly dummy
            #- 0.400 away fires it (12 errors, measured) while another
            #- resistor body does not. They also keep the RPM marker
            #- merged across the array -- rpm.1 wants 1.27 and the
            #- marker only reaches it by bloating over the gaps, which
            #- a 2.000 pitch is too wide for (12 errors the other way).
            #- On DMYPOR, not POR. Both alias to magic's ppolyres, so
            #- the geometry is identical, but PatternHighResistor counts
            #- a finger for every layer whose name starts with "PO"
            #- (patternhighresistor.cpp:44) -- on POR the three dummies
            #- inflated nf to 5 and the CDL claimed five series
            #- resistors against the layout's two, an 85% property
            #- error. No contact and no metal, so nothing extracts.
            band(dm, HROW_C0, HROW_C3)
        elif active and min(active) < r < max(active):
            #- the link: the far end of the pair, shorted so the current
            #- comes back up the second stripe
            band(mr, HROW_C2, HROW_C3)
        por.append("".join(pr))
        cpoxr.append("".join(cp))
        dmypo.append("".join(dm))
        m1.append("".join(mr))

    layers = [["PTAP"] + ptap, ["M1"] + m1, ["PTAPC"] + ptapc,
              ["POR"] + por, ["CPOXR"] + cpoxr, ["DMYPOR"] + dmypo]
    #- Mark B on the RING, explicitly. _mark_body_port cannot be used
    #- here: it takes the fullest M1 row and marks its middle column,
    #- which is right for a tap cell whose M1 is one full width strap
    #- and wrong for this one, whose M1 carries the resistor's straps
    #- as well. It put B in the middle of the cell, on the link between
    #- the two stripes -- so the extracted netlist came out as
    #-   X0 N B bulk / X1 P B bulk
    #- with B as the series mid-node and the guard left unnamed. One
    #- ring column is all that needs naming, but it has to be a ring
    #- column. Row 2 carries no poly, so nothing else is near it.
    b_row, b_col = 2, 1
    m1_rows = layers[1][1:]
    if m1_rows[b_row][b_col] != "x":
        raise ValueError(
            f"M1 row {b_row} col {b_col} is {m1_rows[b_row][b_col]!r}, "
            f"not the ring -- B would land on the wrong shape")
    row = m1_rows[b_row]
    layers[1][1 + b_row] = row[:b_col] + "B" + row[b_col + 1:]
    return {
        "name": name,
        "class": "Gds::GdsPatternHighResistor",
        "abstract": 0,
        "polyWidthAdjust": 0,
        #- the same symbol RPPO* uses, so this is a drop-in for them in
        #- a schematic. Without it cicpy generates one with all three
        #- pins stacked on the left edge 20 apart, and a design that
        #- swapped RPPO4 for this cell had every pin land on one wire:
        #- "xd2<4> VS VS VS", the ladder unwired and B -- the guard --
        #- shorted to VS. cic/res puts P and N 80 apart with B at
        #- (40,20), which is where an existing schematic's wires are.
        "meta": {"symbol": "cic/res"},
        #- the ring cells' own offsets, verbatim: this is what makes the
        #- guard overhang its box and merge with the column beside it
        "yoffset": -0.5,
        "xoffset": -1.5,
        "widthoffset": -2,
        "afterNew": {
            "horizontalGridMultiplier": 1,
            "verticalGridMultiplier": HROW_V_MULT,
            #- the stripes run across the cell, so the device has to be
            #- measured on the other axis: a finger is a row, the width
            #- is the row pitch and the length is the OP rectangle's
            #- width. Without this a 2 stripe row nets out as 34 series
            #- resistors of the column width -- the drawn length read
            #- as a finger count. See patternhighresistor.cpp.
            "transposed": 1,
        },
        #- The OP enclosure paints nothing -- OP has an empty alias in
        #- sky130.tech, so it maps to no magic layer -- but it is NOT
        #- decoration. PatternHighResistor::onPaintEnclosure reads the
        #- resistor's SPICE length straight off this rectangle
        #- (patternhighresistor.cpp:59), so dropping it costs the
        #- netlist its dimensions: "KeyError: 'length'". It is a
        #- measurement rectangle that happens to be invisible.
        #-
        #- The RPO/silicide block does not come from it. Magic derives
        #- that from ppolyres itself, which is what POR maps to.
        "beforePlace": {
            "addEnclosuresByRectangle": [
                ["PO", [HROW_C1 + 1, 0, _hrow_op_cols(), "height"], ["OP"]],
                ["PTAP", ["self"], ["PWT"]],
            ]
        },
        "fillCoordinatesFromStrings": layers,
    }


def _build_hrow_frame(abstract_cells):
    """The horizontal row's frame: a 36C wall and tap, and a column.

    Nothing new is drawn. The wall and the tap are the device's own
    pieces at a wider contact count, so the ring overhangs its box by
    the same amounts a device column's does and a resistor column abuts
    a device column the way two device columns abut each other.

    The column is the transistor column verbatim -- tap, N rows, tap --
    with a resistor row in each wall row instead of a transistor.
    """
    C = HROW_FRAME_C
    #- Named to the DEVICE width-class convention, and that is what
    #- makes the design able to stack these the way it stacks
    #- transistors. cicpy's addTaps derives the tap from the cell name
    #- by replacing a trailing C<n>F<n> (cellgroup.py:1231), so a row
    #- called RES_36C2F0 resolves to RES_36CTAPBOT / RES_36CTAPTOP with
    #- no new code and no per-row taps. That is the whole point: the
    #- library ships the bare row, the design caps the column ONCE --
    #- exactly the split the transistors already use.
    row_cell = f"RES_{C}C{len(HROW_ACTIVE)}F0"
    tap_bot = f"RES_{C}CTAPBOT"
    tap_top = f"RES_{C}CTAPTOP"
    out = [
        build_shared_tap("N", False, abstract_cells, tap_bot, C),
        build_shared_tap("N", True, abstract_cells, tap_top, C),
    ]

    out.append(_build_hrow_unified(row_cell))

    def column(name, rows):
        """A resistor column, written exactly like a transistor column.

        No offsets: tap, N rows, tap. The row carries its own ring, so
        the placer stacks them the way it stacks devices.
        """
        res = [f"XA{i + 2} N{i} P{i} B {row_cell}" for i in range(rows)]
        ports = " ".join(f"P{i} N{i}" for i in range(rows))
        return {
            "name": name,
            "class": "Layout::LayoutDigitalCell",
            #- 1, not 0. calcBoundingRect skips non-instance rects when
            #- this is set (cell.cpp:455), and that is what keeps the
            #- column 16.000 wide. Promoting B to a port adds a port
            #- RECT on the ring, and the ring deliberately overhangs its
            #- box by 0.480 a side -- with 0 the box swallowed that
            #- overhang and came out 16.480, off the 0.4 placement unit,
            #- which would have left a gap against any column abutted to
            #- it. The three instances are all 16.000, so bounding from
            #- instances alone is both correct and what abutment needs.
            "boundaryIgnoreRouting": 1,
            "composite": 1,
            #- No "symbol": cic/res, deliberately. That symbol has three
            #- pins called N, P and B; this cell has a P/N pair per row.
            #- Forcing it wrote a schematic whose header and PININFO
            #- disagreed -- ".subckt REYATR_HRPPO4 N P B" over
            #- "*.PININFO P0:B N0:B B:B" -- and LVS read the header, so
            #- the layout's real pins had nothing to match. Letting
            #- cicpy build the symbol from the ports keeps them in step.
            "spice": [
                f".subckt {name} {ports} B",
                f"XA1 {tap_bot}",
                *res,
                f"XA{rows + 2} {tap_top}",
                ".ends",
            ],
            #- B too: the rows export it (the ring is marked in the
            #- pattern), but a composite still has to promote it or the
            #- column comes out with no body pin -- the "Could not find
            #- B" the old frame never fixed.
            "afterRoute": {"addPortOnRects": [[f"P{i}", "M1"] for i in range(rows)]
                                           + [[f"N{i}", "M1"] for i in range(rows)]
                                           + [["B", "M1"]]},
            "afterPaint": {"resetOrigin": 1},
        }

    #- named by UNIT COUNT, like RPPO4 -- a row is HROW_ACTIVE units,
    #- which is 2, so a 6 row column is HRPPO12. Deriving the name from
    #- the row count rather than writing it down keeps them honest if
    #- the active stripe count ever moves again.
    per_row = len(HROW_ACTIVE)
    for rows in (1, 4, 6):
        out.append(column(f"HRPPO{rows * per_row}", rows))
    #- the brick grid's 2.0 um taps, see BRICK_UM. Appended, so every
    #- cell above keeps its place in the file.
    out.append(build_shared_tap("N", False, abstract_cells,
                                tap_bot + SHORT_TAP_SUFFIX, C, short=True))
    out.append(build_shared_tap("N", True, abstract_cells,
                                tap_top + SHORT_TAP_SUFFIX, C, short=True))
    return out


def _build_abut_tests():
    """The frame's reason to exist, as a check rather than a claim.

    An 11C device column is 8.000 wide and the frame is 8.000 wide, so
    the two stack with NO gap between them -- which is the whole point.
    Every other resistor in this library needs a yoffset at the seam
    because its ring sits inset and two rings land inside the 0.17 um
    li.3 spacing. Here the ring reaches the box edge on all four sides
    and the device's guard overhangs 0.200 into it, so the rings merge
    the way two abutted device columns do. Resistor-on-resistor is in
    the same cell for the same reason.
    """
    def tile(name, spice):
        return {
            "name": name,
            "class": "Layout::LayoutDigitalCell",
            "boundaryIgnoreRouting": 0,
            "composite": 1,
            "spice": spice,
            "afterPaint": {"resetOrigin": 1},
        }

    return [
        #- resistor on resistor: the seam this frame is meant to close
        tile("RESABUTR", [
            ".subckt RESABUTR P1 N1 P2 N2 B",
            "XR1 P1 N1 B RPPO2",
            "XR2 P2 N2 B RPPO2",
            ".ends",
        ]),
        #- resistor beside a device column, both 8.000 wide
        tile("RESABUTM", [
            ".subckt RESABUTM P1 N1 B",
            "XR1 P1 N1 B RPPO2",
            "XM1 B NCH_11CTOP",
            ".ends",
        ]),
    ]


# --- Brick grid regression ----------------------------------------------
#
# The claim is that a column on the 2.0 um tap with an odd number of
# rows is a whole number of BRICK_UM squares, so transistor columns,
# resistor columns and cap banks stack and abut without a remainder.
# These cells are that claim built, and cic/post.py is what checks it:
# box sizes, that the guard ring is one piece of M1 all the way round,
# and that B is a port on it. RESABUTR read 0 DRC and proved nothing
# because nothing asserted what it was for -- these do not get to.

BRICK_ROWS = 5                  # the commonest column in the designs


def brick_names():
    """Every brick regression cell, unprefixed, with what it must measure.

    name -> (width, height) in um. post.py reads this, so a cell cannot
    be added here without being checked there.
    """
    col = (BRICK_ROWS + 1) * DEV_H_UM
    return {
        "BRICKN5": (8.0, col),
        "BRICKP5": (8.0, col),
        "BRICKR5": (16.0, col),
        "BRICKC3": (8.0, col),
        "BRICKH": (32.0, col),
        "BRICKVNN": (8.0, 2 * col),
        "BRICKVPP": (8.0, 2 * col),
        "BRICKVNP": (8.0, 2 * col + BRICK_UM),
        "BRICKVPN": (8.0, 2 * col + BRICK_UM),
    }


def build_brick_tests():
    def tile(name, spice, ports):
        return {
            "name": name,
            "class": "Layout::LayoutDigitalCell",
            #- 1, as in _build_hrow_frame's column: the ring overhangs
            #- the box and a port rect on it would otherwise widen it
            #- off the grid
            "boundaryIgnoreRouting": 1,
            "composite": 1,
            "spice": spice,
            "afterRoute": {"addPortOnRects": ports},
            "afterPaint": {"resetOrigin": 1},
        }

    n = BRICK_ROWS
    cells = []

    def mos_ports(tag=""):
        return [f"{p}{tag}{i}" for i in range(n) for p in "DGS"]

    def mos(name, t):
        dev = f"{t}CH_{TARGET_C}C5F0"
        rows = [f"XA{i + 2} D{i} G{i} S{i} B {dev}" for i in range(n)]
        return tile(name, [
            f".subckt {name} {' '.join(mos_ports())} B",
            f"XA1 {tap_name(t, TARGET_C, False, short=True)}",
            *rows,
            f"XA{n + 2} {tap_name(t, TARGET_C, True, short=True)}",
            ".ends",
        ], [[p, "M1"] for p in mos_ports()] + [["B", "M1"]])

    cells.append(mos("BRICKN5", "N"))
    cells.append(mos("BRICKP5", "P"))

    C = HROW_FRAME_C
    row_cell = f"RES_{C}C{len(HROW_ACTIVE)}F0"
    res_ports = [f"{p}{i}" for i in range(n) for p in "PN"]
    cells.append(tile("BRICKR5", [
        f".subckt BRICKR5 {' '.join(res_ports)} B",
        f"XA1 RES_{C}CTAPBOT{SHORT_TAP_SUFFIX}",
        *[f"XA{i + 2} N{i} P{i} B {row_cell}" for i in range(n)],
        f"XA{n + 2} RES_{C}CTAPTOP{SHORT_TAP_SUFFIX}",
        ".ends",
    ], [[p, "M1"] for p in res_ports] + [["B", "M1"]]))

    ncap = round((n + 1) * DEV_H_UM / BRICK_UM)
    cap_ports = [f"{p}{i}" for i in range(ncap) for p in "AB"]
    cells.append(tile("BRICKC3", [
        f".subckt BRICKC3 {' '.join(cap_ports)}",
        *[f"XA{i + 1} A{i} B{i} CAPX1" for i in range(ncap)],
        ".ends",
    ], [[f"A{i}", "M4"] for i in range(ncap)] + [[f"B{i}", "M5"] for i in range(ncap)]))

    #- side by side: a transistor column, a resistor column and a cap
    #- bank, all the same height with no offsets. The two rings share
    #- one B, which is only true if they merge at the seam.
    cap_h = [f"C{p}" for p in cap_ports]
    cells.append(tile("BRICKH", [
        f".subckt BRICKH {' '.join(mos_ports() + res_ports + cap_h)} B",
        f"XA1 {' '.join(mos_ports())} B BRICKN5",
        f"XB1 {' '.join(res_ports)} B BRICKR5",
        f"XC1 {' '.join(cap_h)} BRICKC3",
        ".ends",
    ], [[p, "M1"] for p in mos_ports() + res_ports] + [["B", "M1"]]
       + [[p, "M4"] for p in cap_h if p[1] == "A"]
       + [[p, "M5"] for p in cap_h if p[1] == "B"]))

    #- One over the other, every type against every type. No ports but
    #- the bodies: these exist for DRC and for post.py to measure the
    #- seam.
    #-
    #- Same type abuts. Opposite types do not, and no tap height fixes
    #- that: the well is drawn 0.640 past the box (the 0.44 enclosure
    #- plus the half row the pattern overhangs), so an N column's pwell
    #- and a P column's nwell overlap by 1.280 at a shared edge --
    #- measured, "Can't overlap those layers" x2 at zero gap. It is the
    #- seam PMOS_BOUNDARY_YOFFSET already opens in TOP. On the grid the
    #- gap is one whole unit, which is the routing channel a design puts
    #- between an N row and a P row anyway.
    gap = round(BRICK_UM / GRID_UM)
    for name, lo, hi in (("BRICKVNN", "N", "N"), ("BRICKVPP", "P", "P"),
                         ("BRICKVNP", "N", "P"), ("BRICKVPN", "P", "N")):
        same = lo == hi
        b_lo, b_hi = ("B", "B") if same else (f"B{lo}", f"B{hi}")
        body = "B" if same else f"B{lo} B{hi}"
        cells.append(tile(name, [
            f".subckt {name} {body}",
            f"XA1 {' '.join(mos_ports('A'))} {b_lo} BRICK{lo}5",
            f"XA2 {' '.join(mos_ports('B'))} {b_hi} BRICK{hi}5"
            + ("" if same else f" yoffset={gap}"),
            ".ends",
        ], [[b, "M1"] for b in body.split()]))
    return cells


def resistor_wrapper_names():
    return [top for _bare, top, _units, _p in FRAMED_VARIANTS]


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
                    build_shared_tap(t, is_top, abstract_cells, tap_name(t, c, is_top), TARGET_C)
                )

    for t in TYPES:
        for c in CONTACTS:
            base = f"{t}CH_{c}C"
            for suffix, intermediate, base_pattern, extra_layers in variants_for_type(t):
                name = variant_name(base, suffix)
                #- target_c is TARGET_C, not c: every cell is 11C WIDE
                #- whatever its contact count. The contacts are the
                #- device -- a 4C cell still has four -- and expand_row
                #- pads the difference with empty columns between the
                #- active region and the right tap, so the device is
                #- unchanged electrically and the cell is a drop in
                #- replacement for any other.
                #-
                #- Per cell widths were tried (2026-08-07) and bought
                #- LELOTEMP_OTAR 2848 -> 2336 um2. They are not worth
                #- it: non-uniform widths mean a column no longer abuts
                #- its neighbour, the tap of a 4C device is a different
                #- shape from the tap of an 11C one, and nothing in the
                #- library lines up with anything else -- including the
                #- resistor frame, which is 11C because 11C is the one
                #- width that lands on the 0.4 placement unit.
                cell = build_concrete(name, c, TARGET_C, abstract_cells, base_pattern, intermediate, extra_layers)
                cells_out.append(cell)
                diode = build_diode(cell)
                if diode is not None:
                    cells_out.append(diode)
            cells_out.append(top_spice(base, t, c))

            cells_list.append(f"{base}1F2")
            cells_list.append(f"{base}5F0")

    #- The brick grid's 2.0 um taps, one pair per type and contact
    #- count for the same reason the 2.4 um ones are: the name is how
    #- cicpy finds them. After the devices, so nothing that exists moves.
    for t in TYPES:
        for c in CONTACTS:
            for is_top in (False, True):
                cells_out.append(build_shared_tap(
                    t, is_top, abstract_cells,
                    tap_name(t, c, is_top, short=True), TARGET_C, short=True))

    write_resistors(abstract_cells)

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
        json.dump({"cells": [*build_brick_tests(), combined_top_spice()]}, f, indent=2)

    


if __name__ == "__main__":
    main()
