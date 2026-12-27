#!/usr/bin/env python3
"""Write mos.spi: one of every transistor in the library, ready to sweep.

The size comes from the schematic of each cell, so the testbench cannot
disagree with the library. All four terminals are connected here:

  NMOS  drain on VDD, gate on G, source and bulk on 0
  PMOS  drain on 0, gate on GP, source and bulk on VDD

GP is VDD minus the voltage on G, so a sweep of G is a sweep of |VGS| for
both. The D cells (the same transistor with a different layout) are left out.
"""
import glob
import os
import re

LIB = "../../design/REY_ATR_SKY130A/"
KEEP = ("L", "W", "nf", "mult", "model")
SAVE = ("id", "gm", "gds", "vth", "vdsat", "cgg")


def key_of(name):
    m = re.match(r"(LVT_)?([NP])CH_(\d+)C(\d)F(\d)$", name)
    return m and (m[1] or "", m[2], int(m[4] + m[5]), int(m[3]))


def cells():
    n = [os.path.basename(f)[len("REYATR_"):-4]
         for f in glob.glob(LIB + "REYATR_*CH_*C*F*.sch")]
    return sorted((c for c in n if key_of(c)), key=key_of)


def size(name):
    s = open(f"{LIB}REYATR_{name}.sch").read()
    s = s[s.index("name=M1"):]
    p = {k: re.search(rf"(?m)^{k}=(\S+)", s)[1] for k in KEEP}
    p["geo"] = " ".join(re.findall(r'(?m)^(?:ad|pd|as|ps|nrd)=.*$', s)
                        ).replace('"', "")
    return p


def main():
    dut, save = [], []
    for c in cells():
        p = size(c)
        pins = "VDD_1V8 G 0 0" if key_of(c)[1] == "N" else "0 GP VDD_1V8 VDD_1V8"
        model = "sky130_fd_pr__" + p["model"]
        dut.append(f"XM_{c} {pins} {model} L={p['L']} W={p['W']} nf={p['nf']} "
                   f"{p['geo']} sa=0 sb=0 sd=0 mult={p['mult']}")
        save += [f".save @m.xm_{c.lower()}.m{model}[{k}]" for k in SAVE]
    with open("mos.spi", "w") as fo:
        fo.write("* Written by gen.py, do not edit\n")
        fo.write("\n".join(dut + save) + "\n")
    print(f"mos.spi: {len(dut)} transistors")


if __name__ == "__main__":
    main()
