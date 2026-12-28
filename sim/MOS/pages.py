#!/usr/bin/env python3
"""Write the web pages about the transistors from the sweeps in output_dc.

  results/mos.csv               every number on the pages
  ../../media/mos_*.svg         the plots
  ../../documents/transistors*  the pages, copied to the site by the docs action
"""
import csv
import glob
import math
import os
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gen
from dc import GMID, sweeps

ROOT = "../../"
TYP = "output_dc/dc_SchGtKttTtVt"
PAGES = [  # file name, which cells, title, colour in the plots
    ("nch_1f2", ("", "N", 12), "NCH, short (1F2)", "#4a90d9"),
    ("nch_5f0", ("", "N", 50), "NCH, long (5F0)", "#1c4e80"),
    ("lvt_nch_5f0", ("LVT_", "N", 50), "LVT NCH, long (5F0)", "#3f8f4f"),
    ("pch_1f2", ("", "P", 12), "PCH, short (1F2)", "#f0953a"),
    ("pch_5f0", ("", "P", 50), "PCH, long (5F0)", "#a3141f"),
    ("lvt_pch_5f0", ("LVT_", "P", 50), "LVT PCH, long (5F0)", "#8a5bb5"),
]


def kind(c):
    lvt, pol, length, _ = gen.key_of(c)
    return (lvt, pol, length)


def read(path):
    out = {}
    for r in csv.DictReader(open(path)):
        d = {k: float(r[k]) for k in ("id", "vgs", "vth", "vdsat", "gm",
                                      "gds", "cgg")}
        d["gain"] = 20 * math.log10(d["gm"] / d["gds"])
        d["ft"] = d["gm"] / (2 * math.pi * d["cgg"])
        out[r["name"], int(r["gmid"])] = d
    return out


def collect():
    typ = read(TYP + ".csv")
    etc = [read(f) for f in glob.glob("output_dc/dc_SchGt*.csv")
           if "Ktt" not in f]
    mc = [read(f) for f in glob.glob("output_dc/dc_SchGtKttmm*.csv")]
    assert len(etc) == 8 and len(mc) == 50, (len(etc), len(mc))
    rows = {}
    for (c, g), t in typ.items():
        r = dict(t)
        for k in t:
            v = [e[c, g][k] for e in etc if (c, g) in e] + [t[k]]
            r[k + "_min"], r[k + "_max"] = min(v), max(v)
        r["missing"] = sum((c, g) not in e for e in etc)
        #- VGS at the same current. The sweeps are read at the same gm/ID,
        #- so take away what the change in current is worth: dV = dI/gm
        dv = [m[c, g]["vgs"] - t["vgs"] - math.log(m[c, g]["id"]/t["id"]) / g
              for m in mc]
        r["svgs"] = st.stdev(dv)
        rows[c, g] = r
    return rows


def three(v):
    """Three digits, and no more zeros than you can read."""
    if v < 0.01:
        return "&lt;0.01"
    return f"{v:.{max(0, 2 - max(-1, int(math.floor(math.log10(v)))))}f}"


def rng(r, k, scale, dec=None):
    """typical, and under it the range over the corners"""
    f = lambda v: three(v * scale) if dec is None else f"{v * scale:.0f}"
    return (f"{f(r[k])}<br><small>{f(r[k + '_min'])} to "
            f"{f(r[k + '_max'])}</small>")


def cur(v):
    """A current with three digits and a sensible unit."""
    for unit, s in (("µA", 1e6), ("nA", 1e9), ("pA", 1e12)):
        if v * s >= 0.0995 or unit == "pA":
            x = v * s
            return f"{x:.{max(0, 2 - int(math.floor(math.log10(x))))}f} {unit}"


def curves():
    d = sweeps(TYP)
    plt.rcParams.update({"font.size": 11, "svg.fonttype": "path",
                         "axes.grid": True, "grid.color": "#dddddd",
                         "svg.hashsalt": "mos"})
    meta = {"Date": None}
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for _, k, title, col in PAGES:
        c = next(c for c in gen.cells() if kind(c) == k and "_4C" in c)
        x = d[c]
        ax.plot(x["vgs"], x["gm"] / np.maximum(x["id"], 1e-30), color=col,
                lw=2, label=f"REYATR_{c}")
    ax.set(xlabel="$|V_{GS}|$ [V]", ylabel="$g_m/I_D$ [1/V]", xlim=(0, 1.8),
           ylim=(0, 32))
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(ROOT + "media/mos_gmid_vgs.svg", metadata=meta,
                facecolor="white")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for _, k, title, col in PAGES:
        c = next(c for c in gen.cells() if kind(c) == k and "_4C" in c)
        x = d[c]
        g = x["gm"] / np.maximum(x["id"], 1e-30)
        m = x["id"] > 1e-12
        ax.semilogx(x["id"][m] * 1e6, g[m], color=col, lw=2,
                    label=f"REYATR_{c}")
    ax.set(xlabel="$|I_D|$ [µA]", ylabel="$g_m/I_D$ [1/V]", ylim=(0, 32),
           xlim=(1e-4, 1e3))
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(ROOT + "media/mos_gmid_id.svg", metadata=meta,
                facecolor="white")
    plt.close("all")


COND = """The numbers are simulated with ngspice on the schematics, with 1.8 V
between drain and source, and the bulk on the source. Voltages and currents
are magnitudes. Typical is 27 C. The range is over slow, fast, slow-fast and
fast-slow, at -40 C and 125 C.
"""


def overview(rows):
    s = """---
layout: page
title: Transistors
---

The library has a limited set of transistors. Pick one of them, and use more
of them in parallel when you need more current. That gives a regular layout,
and you only need to learn a few transistors.

## The names

| Part | Means |
|:-----|:------|
| NCH, PCH | NMOS or PMOS |
| LVT | Low threshold voltage |
| 4C | The width, as the number of contacts on drain and source |
| 1F2, 5F0 | The length, 1.2 or 5.0 times the shortest one |

REYATR_PCH_4C1F2 is a PMOS with 4 contacts and a short gate. All of them have
two fingers.

## How to pick one

Start with $g_m/I_D$, how much transconductance you get for the current. With
10 the transistor is in moderate inversion, close to strong inversion, and it
is fast. With 15 you use less current for the same $g_m$. With 20 it is close
to weak inversion, small currents need large transistors, and it is slow.

The current you have divided by the current in the table is the number of
transistors you need in parallel. Then check that $V_{GS}$ and $V_{DSAT}$ fit
in the supply, also in the corners.

Use the long ones when you need output resistance, like in current mirrors,
and the short ones when you need speed.

The first figure shows how $g_m/I_D$ falls when the gate voltage goes up. Look
at how far apart the transistors are at the same $g_m/I_D$, that is the
difference in threshold voltage.

![](media/mos_gmid_vgs.svg)

Be careful with the PMOS. The curves have a flat part at a $g_m/I_D$ of about
15 for the short ones and 17 for the long ones. It is most likely the model,
and not how the transistor behaves. On the flat part the current can change by
ten times while $g_m/I_D$ stays the same, so the numbers at 15 mean little. For
the PMOS without LVT, stay at 12 or below, or choose the current and read
$g_m/I_D$ from the simulation.

The second figure is the same against the current. Follow one height, for
example 15, to see how much current each of them takes.

![](media/mos_gmid_id.svg)

"""
    s += "## Typical numbers\n\n" + COND
    for g in GMID:
        s += (f"\n### $g_m/I_D$ = {g}\n\n| Transistor | W/L [µm] | $I_D$ "
              "| $V_{GS}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] |\n"
              "|:--|:--|--:|--:|--:|--:|\n")
        for f, k, title, _ in PAGES:
            for c in gen.cells():
                if kind(c) != k or gen.key_of(c)[3] not in (2, 4, 8, 11):
                    continue
                r = rows.get((c, g))
                if not r:
                    continue
                p = gen.size(c)
                s += (f"| [{c}](transistors_{f}.html) | {p['W']}/{p['L']} "
                      f"| {cur(r['id'])} | {r['vgs']*1e3:.0f} "
                      f"| {r['vdsat']*1e3:.0f} | {r['gain']:.0f} |\n")
    s += "\n## All sizes, with corners and mismatch\n\n"
    for f, k, title, _ in PAGES:
        s += f"- [{title}](transistors_{f}.html)\n"
    return s


def page(f, k, title, rows):
    s = f"""---
layout: page
title: "{title}"
---

[All transistors](transistors.html)

{COND}
$\\sigma(V_{{GS}})$ is the mismatch of one transistor, as a voltage on the gate at
the same current, from 50 Monte-Carlo runs. For the offset of a pair, multiply
by $\\sqrt{{2}}$. $f_T$ is $g_m/2\\pi C_{{gg}}$ of the transistor alone, without the
wires.
"""
    if k[1] == "P" and not k[0]:
        s += ("\nThe model has a flat part around $g_m/I_D$ = 15 to 17, so don't "
              "trust the numbers at 15 and 20 for these. See "
              "[All transistors](transistors.html).\n")
    for g in GMID:
        starred = False
        s += (f"\n## $g_m/I_D$ = {g}\n\n| Cell | W/L [µm] | $I_D$ [µA] "
              "| $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] "
              "| $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\\sigma(V_{GS})$ [mV] |\n"
              "|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|\n")
        for c in gen.cells():
            r = rows.get((c, g))
            if kind(c) != k or not r:
                continue
            p = gen.size(c)
            star = " *" if r["missing"] else ""
            starred |= bool(star)
            s += (f"| {c}{star} | {p['W']}/{p['L']} | {rng(r, 'id', 1e6)} "
                  f"| {rng(r, 'vgs', 1e3, 0)} | {rng(r, 'vth', 1e3, 0)} "
                  f"| {rng(r, 'vdsat', 1e3, 0)} | {rng(r, 'gain', 1, 0)} "
                  f"| {rng(r, 'ft', 1e-9)} | {r['svgs']*1e3:.1f} |\n")
        if starred:
            s += ("\n\\* Does not get to this $g_m/I_D$ in every corner at 125 C, "
                  "and those corners are not in the range.\n")
    return s


def main():
    os.makedirs("results", exist_ok=True)
    os.makedirs(ROOT + "media", exist_ok=True)
    os.makedirs(ROOT + "documents", exist_ok=True)
    rows = collect()
    keys = list(next(iter(rows.values())))
    with open("results/mos.csv", "w", newline="") as fo:
        w = csv.writer(fo, lineterminator="\n")
        w.writerow(["name", "gmid", *keys])
        for (c, g), r in rows.items():
            w.writerow([c, g, *(f"{r[k]:.4g}" for k in keys)])
    curves()
    with open(ROOT + "documents/transistors.md", "w") as fo:
        fo.write(overview(rows))
    for f, k, title, _ in PAGES:
        with open(f"{ROOT}documents/transistors_{f}.md", "w") as fo:
            fo.write(page(f, k, title, rows))
    print(f"{len(rows)} rows, {len(PAGES) + 1} pages")


if __name__ == "__main__":
    main()
