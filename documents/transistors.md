---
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

## Typical numbers

The numbers are simulated with ngspice on the schematics, with 1.8 V
between drain and source, and the bulk on the source. Voltages and currents
are magnitudes. Typical is 27 C. The range is over slow, fast, slow-fast and
fast-slow, at -40 C and 125 C.

### $g_m/I_D$ = 10

| Transistor | W/L [µm] | $I_D$ | $V_{GS}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] |
|:--|:--|--:|--:|--:|--:|
| [NCH_2C1F2](transistors_nch_1f2.html) | 1.92/0.22 | 31.4 µA | 832 | 122 | 34 |
| [NCH_4C1F2](transistors_nch_1f2.html) | 3.2/0.22 | 59.7 µA | 820 | 139 | 34 |
| [NCH_8C1F2](transistors_nch_1f2.html) | 5.76/0.22 | 116 µA | 831 | 140 | 34 |
| [NCH_11C1F2](transistors_nch_1f2.html) | 7.68/0.22 | 163 µA | 827 | 140 | 33 |
| [NCH_2C5F0](transistors_nch_5f0.html) | 1.92/0.94 | 8.44 µA | 770 | 169 | 44 |
| [NCH_4C5F0](transistors_nch_5f0.html) | 3.2/0.94 | 15.5 µA | 772 | 168 | 46 |
| [NCH_8C5F0](transistors_nch_5f0.html) | 5.76/0.94 | 28.8 µA | 771 | 167 | 46 |
| [NCH_11C5F0](transistors_nch_5f0.html) | 7.68/0.94 | 37.7 µA | 769 | 165 | 46 |
| [LVT_NCH_2C5F0](transistors_lvt_nch_5f0.html) | 1.92/0.94 | 8.80 µA | 659 | 160 | 39 |
| [LVT_NCH_4C5F0](transistors_lvt_nch_5f0.html) | 3.2/0.94 | 14.9 µA | 657 | 160 | 39 |
| [LVT_NCH_8C5F0](transistors_lvt_nch_5f0.html) | 5.76/0.94 | 27.8 µA | 653 | 158 | 40 |
| [LVT_NCH_11C5F0](transistors_lvt_nch_5f0.html) | 7.68/0.94 | 38.1 µA | 650 | 156 | 40 |
| [PCH_2C1F2](transistors_pch_1f2.html) | 1.92/0.22 | 7.70 µA | 940 | 161 | 33 |
| [PCH_4C1F2](transistors_pch_1f2.html) | 3.2/0.22 | 14.6 µA | 977 | 170 | 33 |
| [PCH_8C1F2](transistors_pch_1f2.html) | 5.76/0.22 | 26.8 µA | 994 | 171 | 33 |
| [PCH_11C1F2](transistors_pch_1f2.html) | 7.68/0.22 | 36.5 µA | 997 | 170 | 32 |
| [PCH_2C5F0](transistors_pch_5f0.html) | 1.92/0.94 | 2.33 µA | 1106 | 182 | 58 |
| [PCH_4C5F0](transistors_pch_5f0.html) | 3.2/0.94 | 3.86 µA | 1138 | 175 | 55 |
| [PCH_8C5F0](transistors_pch_5f0.html) | 5.76/0.94 | 6.92 µA | 1154 | 174 | 54 |
| [PCH_11C5F0](transistors_pch_5f0.html) | 7.68/0.94 | 9.59 µA | 1164 | 177 | 55 |
| [LVT_PCH_2C5F0](transistors_lvt_pch_5f0.html) | 1.92/0.94 | 1.21 µA | 521 | 149 | 36 |
| [LVT_PCH_4C5F0](transistors_lvt_pch_5f0.html) | 3.2/0.94 | 2.33 µA | 554 | 151 | 38 |
| [LVT_PCH_8C5F0](transistors_lvt_pch_5f0.html) | 5.76/0.94 | 4.66 µA | 581 | 154 | 39 |
| [LVT_PCH_11C5F0](transistors_lvt_pch_5f0.html) | 7.68/0.94 | 6.06 µA | 582 | 149 | 37 |

### $g_m/I_D$ = 15

| Transistor | W/L [µm] | $I_D$ | $V_{GS}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] |
|:--|:--|--:|--:|--:|--:|
| [NCH_2C1F2](transistors_nch_1f2.html) | 1.92/0.22 | 8.06 µA | 723 | 71 | 34 |
| [NCH_4C1F2](transistors_nch_1f2.html) | 3.2/0.22 | 18.4 µA | 725 | 90 | 35 |
| [NCH_8C1F2](transistors_nch_1f2.html) | 5.76/0.22 | 38.3 µA | 742 | 93 | 35 |
| [NCH_11C1F2](transistors_nch_1f2.html) | 7.68/0.22 | 55.7 µA | 740 | 95 | 34 |
| [NCH_2C5F0](transistors_nch_5f0.html) | 1.92/0.94 | 2.52 µA | 672 | 104 | 44 |
| [NCH_4C5F0](transistors_nch_5f0.html) | 3.2/0.94 | 5.06 µA | 681 | 107 | 47 |
| [NCH_8C5F0](transistors_nch_5f0.html) | 5.76/0.94 | 9.50 µA | 681 | 108 | 48 |
| [NCH_11C5F0](transistors_nch_5f0.html) | 7.68/0.94 | 12.6 µA | 680 | 105 | 47 |
| [LVT_NCH_2C5F0](transistors_lvt_nch_5f0.html) | 1.92/0.94 | 2.91 µA | 569 | 100 | 39 |
| [LVT_NCH_4C5F0](transistors_lvt_nch_5f0.html) | 3.2/0.94 | 4.93 µA | 567 | 100 | 39 |
| [LVT_NCH_8C5F0](transistors_lvt_nch_5f0.html) | 5.76/0.94 | 9.22 µA | 563 | 99 | 40 |
| [LVT_NCH_11C5F0](transistors_lvt_nch_5f0.html) | 7.68/0.94 | 12.7 µA | 562 | 98 | 40 |
| [PCH_2C1F2](transistors_pch_1f2.html) | 1.92/0.22 | 0.529 µA | 736 | 61 | 33 |
| [PCH_4C1F2](transistors_pch_1f2.html) | 3.2/0.22 | 1.93 µA | 819 | 78 | 33 |
| [PCH_8C1F2](transistors_pch_1f2.html) | 5.76/0.22 | 3.66 µA | 838 | 79 | 33 |
| [PCH_11C1F2](transistors_pch_1f2.html) | 7.68/0.22 | 4.80 µA | 838 | 78 | 32 |
| [PCH_2C5F0](transistors_pch_5f0.html) | 1.92/0.94 | 0.525 µA | 987 | 101 | 61 |
| [PCH_4C5F0](transistors_pch_5f0.html) | 3.2/0.94 | 0.966 µA | 1027 | 100 | 57 |
| [PCH_8C5F0](transistors_pch_5f0.html) | 5.76/0.94 | 1.75 µA | 1044 | 100 | 56 |
| [PCH_11C5F0](transistors_pch_5f0.html) | 7.68/0.94 | 2.31 µA | 1050 | 100 | 57 |
| [LVT_PCH_2C5F0](transistors_lvt_pch_5f0.html) | 1.92/0.94 | 0.191 µA | 373 | 69 | 36 |
| [LVT_PCH_4C5F0](transistors_lvt_pch_5f0.html) | 3.2/0.94 | 0.360 µA | 404 | 70 | 37 |
| [LVT_PCH_8C5F0](transistors_lvt_pch_5f0.html) | 5.76/0.94 | 0.714 µA | 431 | 72 | 38 |
| [LVT_PCH_11C5F0](transistors_lvt_pch_5f0.html) | 7.68/0.94 | 0.933 µA | 433 | 69 | 36 |

### $g_m/I_D$ = 20

| Transistor | W/L [µm] | $I_D$ | $V_{GS}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] |
|:--|:--|--:|--:|--:|--:|
| [NCH_2C1F2](transistors_nch_1f2.html) | 1.92/0.22 | 1.47 µA | 625 | 48 | 35 |
| [NCH_4C1F2](transistors_nch_1f2.html) | 3.2/0.22 | 2.89 µA | 620 | 54 | 34 |
| [NCH_8C1F2](transistors_nch_1f2.html) | 5.76/0.22 | 6.78 µA | 644 | 56 | 34 |
| [NCH_11C1F2](transistors_nch_1f2.html) | 7.68/0.22 | 9.84 µA | 642 | 57 | 33 |
| [NCH_2C5F0](transistors_nch_5f0.html) | 1.92/0.94 | 0.459 µA | 575 | 62 | 43 |
| [NCH_4C5F0](transistors_nch_5f0.html) | 3.2/0.94 | 1.15 µA | 597 | 66 | 47 |
| [NCH_8C5F0](transistors_nch_5f0.html) | 5.76/0.94 | 2.23 µA | 599 | 67 | 47 |
| [NCH_11C5F0](transistors_nch_5f0.html) | 7.68/0.94 | 2.95 µA | 597 | 64 | 46 |
| [LVT_NCH_2C5F0](transistors_lvt_nch_5f0.html) | 1.92/0.94 | 0.723 µA | 490 | 62 | 39 |
| [LVT_NCH_4C5F0](transistors_lvt_nch_5f0.html) | 3.2/0.94 | 1.23 µA | 488 | 62 | 39 |
| [LVT_NCH_8C5F0](transistors_lvt_nch_5f0.html) | 5.76/0.94 | 2.33 µA | 485 | 62 | 40 |
| [LVT_NCH_11C5F0](transistors_lvt_nch_5f0.html) | 7.68/0.94 | 3.29 µA | 485 | 61 | 40 |
| [PCH_2C1F2](transistors_pch_1f2.html) | 1.92/0.22 | 2.70 nA | 408 | 44 | 33 |
| [PCH_4C1F2](transistors_pch_1f2.html) | 3.2/0.22 | 4.39 nA | 442 | 46 | 33 |
| [PCH_8C1F2](transistors_pch_1f2.html) | 5.76/0.22 | 7.99 nA | 459 | 46 | 33 |
| [PCH_11C1F2](transistors_pch_1f2.html) | 7.68/0.22 | 15.7 nA | 485 | 46 | 32 |
| [PCH_2C5F0](transistors_pch_5f0.html) | 1.92/0.94 | 4.16 nA | 706 | 47 | 61 |
| [PCH_4C5F0](transistors_pch_5f0.html) | 3.2/0.94 | 4.48 nA | 720 | 43 | 57 |
| [PCH_8C5F0](transistors_pch_5f0.html) | 5.76/0.94 | 7.70 nA | 734 | 43 | 56 |
| [PCH_11C5F0](transistors_pch_5f0.html) | 7.68/0.94 | 16.7 nA | 767 | 44 | 56 |
| [LVT_PCH_2C5F0](transistors_lvt_pch_5f0.html) | 1.92/0.94 | 18.0 nA | 237 | 42 | 36 |
| [LVT_PCH_4C5F0](transistors_lvt_pch_5f0.html) | 3.2/0.94 | 25.6 nA | 253 | 42 | 37 |
| [LVT_PCH_8C5F0](transistors_lvt_pch_5f0.html) | 5.76/0.94 | 33.5 nA | 256 | 41 | 37 |
| [LVT_PCH_11C5F0](transistors_lvt_pch_5f0.html) | 7.68/0.94 | 71.5 nA | 285 | 41 | 37 |

## All sizes, with corners and mismatch

- [NCH, short (1F2)](transistors_nch_1f2.html)
- [NCH, long (5F0)](transistors_nch_5f0.html)
- [LVT NCH, long (5F0)](transistors_lvt_nch_5f0.html)
- [PCH, short (1F2)](transistors_pch_1f2.html)
- [PCH, long (5F0)](transistors_pch_5f0.html)
- [LVT PCH, long (5F0)](transistors_lvt_pch_5f0.html)
