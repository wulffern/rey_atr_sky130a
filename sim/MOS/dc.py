#!/usr/bin/env python3
"""Read a sweep at a few values of gm/ID. cicsim calls main() after each run.

Writes <run>.csv with one line per transistor and gm/ID. Voltages and
currents are magnitudes, so PMOS and NMOS read the same.
"""
import csv
import re

import numpy as np
from cicsim.ngraw import toDataFrame

GMID = (10, 15, 20)
COLS = ("id", "vgs", "vth", "vdsat", "gm", "gds", "cgg")
TEMP = {"Tl": -40, "Tt": 27, "Tm": 42.4, "Th": 125}


def check_temperature(name):
    """The corner name is only a name. Look at what ngspice did."""
    corner = re.search(r"Vt|Vl|Vh", name) and re.search(r"T(l|t|m|h)(?=V)", name)
    ran = re.findall(r"TEMP = ([-\d.]+)", open(name + ".log").read())
    want = TEMP[corner[0]]
    if not ran or any(abs(float(t) - want) > 0.01 for t in ran):
        raise SystemExit(f"{name}: ran at {set(ran)} C, should be {want} C")


def sweeps(name):
    """{transistor: {parameter: values}}, with vgs in every one of them."""
    df = toDataFrame(name + ".raw")
    vgs = df["v(g)"].to_numpy()
    out = {}
    for c in df.columns:
        m = re.search(r"@m\.xm_(\w+)\.m\w+\[(\w+)\]", c)
        if m:
            d = out.setdefault(m[1].upper(), {"vgs": vgs})
            d[m[2]] = np.abs(df[c].to_numpy())
    return out


def at_gmid(d, target):
    """Interpolate where gm/ID falls through target, seen from high VGS.

    None if the transistor does not get there. That happens when it is hot,
    since weak inversion stops at q/nkT. Just below the top the curve is flat
    and VGS means nothing, so ask for 5 percent more than the target.
    """
    g = d["gm"] / np.maximum(d["id"], 1e-30)
    if g.max() < 1.05 * target:
        return None
    above = np.where(g >= target)[0]
    if len(above) == 0 or above[-1] == len(g) - 1:
        return None
    i = above[-1]
    t = (g[i] - target) / (g[i] - g[i + 1])
    r = {}
    for k in COLS:
        a, b = d[k][i], d[k][i + 1]
        log = k in ("id", "gm", "gds")
        r[k] = float(a * (b / a) ** t if log else a + (b - a) * t)
    return r


def main(name):
    check_temperature(name)
    with open(name + ".csv", "w", newline="") as fo:
        w = csv.writer(fo, lineterminator="\n")
        w.writerow(["name", "gmid", *COLS])
        for c, d in sweeps(name).items():
            for g in GMID:
                r = at_gmid(d, g)
                if r:
                    w.writerow([c, g, *(f"{r[k]:.6g}" for k in COLS)])


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
