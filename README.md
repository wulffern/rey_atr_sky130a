[![GDS](../../actions/workflows/gds.yaml/badge.svg)](../../actions/workflows/gds.yaml)
[![DRC](../../actions/workflows/drc.yaml/badge.svg)](../../actions/workflows/drc.yaml)
[![LVS](../../actions/workflows/lvs.yaml/badge.svg)](../../actions/workflows/lvs.yaml)
[![DOCS](../../actions/workflows/docs.yaml/badge.svg)](../../actions/workflows/docs.yaml)

# Who

Carsten Wulff

# Why

A transistor library for SKY130A. Regular transistors are easy to place and
route, and you only need to learn a few of them.

It is the successor of [jnw_atr_sky130A](https://github.com/analogicus/jnw_atr_sky130A).

# How

NCH is an NMOS, and PCH is a PMOS. LVT has a low threshold voltage. The width is
set by the number of contacts, 2C to 11C. The length is a multiple of the
minimum, 1F2 is 1.2 times and 5F0 is 5 times.

REYATR_NCH_2C1F2 is an NMOS with 2 contacts on drain and source and a gate that
is 1.2 times the shortest one.

![](media/REYATR_NCH_2C1F2.svg)

REYATR_NCH_2C5F0 has the same width, and a gate that is 5 times the shortest one.

![](media/REYATR_NCH_2C5F0.svg)

See [Transistors](https://analogicus.com/rey_atr_sky130a/transistors.html) for
the current, gate voltage and gain of all of them.

# What

| What        | Where |
| :----       | :---- |
| Schematics, symbols and layout | `design/REY_ATR_SKY130A/` |
| Testbench for the transistors  | `sim/MOS/` |

The library also has resistors and a capacitor.

# Simulate

```bash
cd sim/MOS
make all
```

It sweeps all the transistors, in typical, the corners and 50 Monte-Carlo runs,
and writes the web pages in `documents/`. It takes less than a minute.
