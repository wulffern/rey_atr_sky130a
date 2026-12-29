#!/usr/bin/env python3
"""Check the brick regression cells that ip.py generates.

Runs after every `make ip` (core.make calls ../cic/post.py when it
exists). DRC and LVS do not say what these cells are for: a column whose
guard ring is cut still reads 0 DRC, and LVS matches it because the
bodies meet through the well. So this reads the .mag files that were
just written and asserts the three things the brick grid claims:

  box    every brick is a whole number of BRICK_UM squares, at exactly
         the size ip.brick_names() says
  ring   the guard is ONE piece, on the tap diffusion and on the metal
         over it, and it runs unbroken along all four sides of the box
  body   B is a port of the brick, it sits on that ring, and so does the
         B of every tap and device inside

and it measures the seam between two bricks stacked on each other, so
the number in the documentation is one that was read off the layout.
"""
import os
import re
import sys

import click

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ip  # noqa: E402

PREFIX = "REYATR_"
MAG_PER_UM = 200            # magscale 1 2: one .mag unit is 5 nm
EPS = 1e-6


class Mag:
    """The little of a .mag file this check needs."""

    def __init__(self, path):
        self.rects = {}         # layer -> [(x1, y1, x2, y2)]
        self.uses = []          # (cell, inst, dx, dy)
        self.labels = []        # (layer, x1, y1, x2, y2, text, is_port)
        self.bbox = None
        layer = None
        use = None
        with open(path) as f:
            for line in f:
                t = line.split()
                if not t:
                    continue
                if t[0] == "<<":
                    layer = t[1]
                elif t[0] == "rect" and layer not in (None, "labels", "properties", "end"):
                    self.rects.setdefault(layer, []).append(tuple(int(v) for v in t[1:5]))
                elif t[0] == "use":
                    use = (t[1], t[2])
                elif t[0] == "transform" and use:
                    a, b, c, d, e, g = (int(v) for v in t[1:7])
                    if (a, b, d, e) != (1, 0, 0, 1):
                        raise click.ClickException(
                            f"{path}: {use[1]} is rotated or mirrored, the ring check only knows translation")
                    self.uses.append((use[0], use[1], c, g))
                    use = None
                elif t[0] == "flabel":
                    self.labels.append([t[1], *(int(v) for v in t[3:7]), t[-1], False])
                elif t[0] == "port" and self.labels:
                    self.labels[-1][-1] = True
                elif t[0] == "string" and t[1] == "FIXED_BBOX":
                    self.bbox = tuple(int(v) for v in t[2:6])
                elif t[0] == "rect" and layer == "checkpaint" and self.bbox is None:
                    self.bbox = tuple(int(v) for v in t[1:5])


class Lib:
    def __init__(self, magdir):
        self.magdir = magdir
        self.cache = {}

    def cell(self, name):
        if name not in self.cache:
            path = os.path.join(self.magdir, name + ".mag")
            if not os.path.exists(path):
                raise click.ClickException(f"{path} was not generated")
            self.cache[name] = Mag(path)
        return self.cache[name]

    def flat(self, name, layer, dx=0, dy=0, path=""):
        """Every rectangle of one layer, in the top cell's coordinates."""
        m = self.cell(name)
        out = [(x1 + dx, y1 + dy, x2 + dx, y2 + dy) for x1, y1, x2, y2 in m.rects.get(layer, [])]
        for cell, inst, ux, uy in m.uses:
            out += self.flat(cell, layer, dx + ux, dy + uy, f"{path}/{inst}")
        return out

    def body_labels(self, name, dx=0, dy=0, path=""):
        """The B label of every cell under `name`, as (path, rect)."""
        m = self.cell(name)
        out = []
        for cell, inst, ux, uy in m.uses:
            sub = self.cell(cell)
            here = f"{path}/{inst}"
            for _layer, x1, y1, x2, y2, text, _port in sub.labels:
                if text == "B":
                    out.append((here, (x1 + dx + ux, y1 + dy + uy, x2 + dx + ux, y2 + dy + uy)))
            out += self.body_labels(cell, dx + ux, dy + uy, here)
        return out


def touch(a, b):
    """Overlapping, or abutting along an edge. A shared corner is not a connection."""
    ox = min(a[2], b[2]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[1], b[1])
    return (ox > 0 and oy >= 0) or (ox >= 0 and oy > 0)


def components(rects):
    parent = list(range(len(rects)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    order = sorted(range(len(rects)), key=lambda i: rects[i][0])
    for n, i in enumerate(order):
        for j in order[n + 1:]:
            if rects[j][0] > rects[i][2]:
                break
            if touch(rects[i], rects[j]):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(rects)):
        groups.setdefault(find(i), []).append(rects[i])
    return list(groups.values())


def bbox(rects):
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[2] for r in rects), max(r[3] for r in rects))


def covered(rects, axis, at, lo, hi):
    """Is the line `axis = at` covered without a break from lo to hi?"""
    o = 1 - axis
    spans = sorted((r[o], r[o + 2]) for r in rects if r[axis] <= at <= r[axis + 2])
    reach = lo
    for a, b in spans:
        if a > reach:
            return False
        reach = max(reach, b)
        if reach >= hi:
            return True
    return reach >= hi


def um(v):
    return v / MAG_PER_UM


def ring_of(lib, name, layer, box):
    """The component of `layer` that is the guard of the brick in `box`.

    The guard is the piece that reaches the box's own left edge; the
    devices' terminals are on the same metal but never get that far out.
    """
    x1, y1, x2, y2 = box
    rects = [r for r in lib.flat(name, layer)]
    mid = (y1 + y2) // 2
    for comp in components(rects):
        if any(r[0] <= x1 <= r[2] and r[1] <= mid <= r[3] for r in comp):
            return comp
    return None


def check_ring(lib, name, box, layers, errors):
    """Assert the guard of the brick in `box` is closed on every layer.

    Returns the metal ring, for the seam measurement.
    """
    x1, y1, x2, y2 = box
    metal = None
    for layer in layers:
        ring = ring_of(lib, name, layer, box)
        if ring is None:
            errors.append(f"{name}: no {layer} guard at the left edge of the box")
            continue
        bx1, by1, bx2, by2 = bbox(ring)
        #- the straps: the bottom and the top of the ring, edge to edge
        for label, at in (("bottom", by1), ("top", by2)):
            if not covered(ring, 1, at, x1, x2):
                errors.append(f"{name}: {layer} guard is cut along its {label} strap")
        #- the walls: the box's own edges, strap to strap
        for label, at in (("left", x1), ("right", x2)):
            if not covered(ring, 0, at, by1, by2):
                errors.append(f"{name}: {layer} guard is cut along the {label} wall")
        if by1 < y1 - EPS or by2 > y2 + EPS:
            errors.append(
                f"{name}: {layer} guard runs {um(by1):.3f}..{um(by2):.3f}, outside the "
                f"box {um(y1):.3f}..{um(y2):.3f}")
        if layer == "locali":
            metal = ring
    return metal


def on_ring(rect, ring):
    return any(touch(rect, r) for r in ring)


@click.command()
@click.option("--magdir", default=os.path.join(HERE, "..", "design", "REY_ATR_SKY130A"),
              show_default=True, help="Directory of the generated .mag files.")
def main(magdir):
    """Assert the brick regression cells are on the grid and ringed."""
    lib = Lib(magdir)
    grid = ip.BRICK_UM
    errors = []
    rows = []

    #- 1. every brick is the size it claims, and on the grid
    for short, (w, h) in ip.brick_names().items():
        name = PREFIX + short
        box = lib.cell(name).bbox
        got = (um(box[2] - box[0]), um(box[3] - box[1]))
        ok = abs(got[0] - w) < EPS and abs(got[1] - h) < EPS
        ongrid = all(abs(v / grid - round(v / grid)) < EPS for v in got)
        if not ok:
            errors.append(f"{name}: box is {got[0]:.3f} x {got[1]:.3f}, expected {w:.3f} x {h:.3f}")
        if not ongrid:
            errors.append(f"{name}: box {got[0]:.3f} x {got[1]:.3f} is off the {grid:.1f} um grid")
        rows.append((short, f"{got[0]:.1f} x {got[1]:.1f}",
                     f"{round(got[0] / grid)} x {round(got[1] / grid)}"))

    #- 2. each ringed brick: one closed guard, B on it, every body on it
    rings = {"BRICKN5": ("ptap", "locali"), "BRICKP5": ("ntap", "locali"),
             "BRICKR5": ("ptap", "locali")}
    for short, layers in rings.items():
        name = PREFIX + short
        m = lib.cell(name)
        metal = check_ring(lib, name, m.bbox, layers, errors)
        if metal is None:
            continue
        ports = [lab for lab in m.labels if lab[5] == "B"]
        if not ports:
            errors.append(f"{name}: no B label, the body is not exported")
        for lab in ports:
            if not lab[6]:
                errors.append(f"{name}: B is a label but not a port")
            if not on_ring(tuple(lab[1:5]), metal):
                errors.append(f"{name}: B is at {tuple(um(v) for v in lab[1:5])}, off the guard")
        for path, rect in lib.body_labels(name):
            if not on_ring(rect, metal):
                errors.append(f"{name}: body of {path} is not on the guard")

    #- 3. side by side: the two guards are one net only if they merge
    name = PREFIX + "BRICKH"
    m = lib.cell(name)
    metal = check_ring(lib, name, m.bbox[:2] + (m.bbox[0] + round(8.0 * MAG_PER_UM), m.bbox[3]),
                       ("locali",), errors)
    if metal is not None:
        for path, rect in lib.body_labels(name):
            if not on_ring(rect, metal):
                errors.append(f"{name}: body of {path} is not on the shared guard")
        ports = [lab for lab in m.labels if lab[5] == "B"]
        if not ports or not all(lab[6] and on_ring(tuple(lab[1:5]), metal) for lab in ports):
            errors.append(f"{name}: B is not a port on the shared guard")

    #- 4. stacked: measure the seam between the two guards
    col = round((ip.BRICK_ROWS + 1) * ip.DEV_H_UM * MAG_PER_UM)
    #- the one empty outer row of a short tap straddles the box edge, so
    #- half of it is inside: the strap stops half a row short of the box
    outer = round(ip.GRID_UM / 2 * MAG_PER_UM)
    seams = []
    for short in ("BRICKVNN", "BRICKVPP", "BRICKVNP", "BRICKVPN"):
        name = PREFIX + short
        m = lib.cell(name)
        x1, y1, x2, y2 = m.bbox
        lo = ring_of(lib, name, "locali", (x1, y1, x2, y1 + col))
        hi = ring_of(lib, name, "locali", (x1, y2 - col, x2, y2))
        if lo is None or hi is None:
            errors.append(f"{name}: could not find both guards")
            continue
        gap = bbox(hi)[1] - bbox(lo)[3]
        space = (y2 - y1) - 2 * col
        if gap != space + 2 * outer:
            errors.append(
                f"{name}: guards are {um(gap):.3f} apart, expected "
                f"{um(space + 2 * outer):.3f} ({um(space):.1f} between boxes)")
        seams.append((short, um(space), um(gap)))

    click.echo("brick regression (cic/post.py)")
    for short, size, units in rows:
        click.echo(f"  {short:10s} {size:>13s} um  = {units} bricks")
    for short, space, gap in seams:
        click.echo(f"  {short:10s} boxes {space:.1f} um apart, guards {gap:.3f} um apart")
    if errors:
        for e in errors:
            click.secho(f"  FAIL {e}", fg="red")
        raise SystemExit(1)
    click.secho("  OK: boxes on the grid, guards closed, B exported", fg="green")


if __name__ == "__main__":
    main()
