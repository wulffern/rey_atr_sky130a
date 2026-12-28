---
layout: page
title: "LVT NCH, long (5F0)"
---

[All transistors](transistors.html)

The numbers are simulated with ngspice on the schematics, with 1.8 V
between drain and source, and the bulk on the source. Voltages and currents
are magnitudes. Typical is 27 C. The range is over slow, fast, slow-fast and
fast-slow, at -40 C and 125 C.

$\sigma(V_{GS})$ is the mismatch of one transistor, as a voltage on the gate at
the same current, from 50 Monte-Carlo runs. For the offset of a pair, multiply
by $\sqrt{2}$. $f_T$ is $g_m/2\pi C_{gg}$ of the transistor alone, without the
wires.

## $g_m/I_D$ = 10

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| LVT_NCH_2C5F0 | 1.92/0.94 | 8.80<br><small>4.83 to 14.8</small> | 659<br><small>556 to 744</small> | 497<br><small>381 to 582</small> | 160<br><small>147 to 177</small> | 39<br><small>39 to 40</small> | 1.57<br><small>0.984 to 2.34</small> | 4.7 |
| LVT_NCH_3C5F0 | 2.56/0.94 | 11.9<br><small>6.63 to 19.6</small> | 658<br><small>554 to 743</small> | 495<br><small>380 to 581</small> | 160<br><small>147 to 177</small> | 39<br><small>39 to 40</small> | 1.56<br><small>0.980 to 2.33</small> | 2.7 |
| LVT_NCH_4C5F0 | 3.2/0.94 | 14.9<br><small>8.43 to 24.5</small> | 657<br><small>554 to 741</small> | 495<br><small>379 to 580</small> | 160<br><small>147 to 177</small> | 39<br><small>39 to 40</small> | 1.56<br><small>0.977 to 2.33</small> | 3.1 |
| LVT_NCH_5C5F0 | 3.84/0.94 | 18.1<br><small>10.4 to 29.5</small> | 655<br><small>555 to 738</small> | 493<br><small>380 to 576</small> | 159<br><small>147 to 176</small> | 39<br><small>39 to 40</small> | 1.57<br><small>0.993 to 2.33</small> | 3.0 |
| LVT_NCH_6C5F0 | 4.48/0.94 | 21.4<br><small>12.4 to 34.5</small> | 654<br><small>556 to 735</small> | 491<br><small>381 to 573</small> | 159<br><small>146 to 175</small> | 40<br><small>39 to 40</small> | 1.58<br><small>1.01 to 2.33</small> | 3.2 |
| LVT_NCH_7C5F0 | 5.12/0.94 | 24.6<br><small>14.4 to 39.5</small> | 653<br><small>557 to 733</small> | 490<br><small>381 to 571</small> | 159<br><small>146 to 175</small> | 40<br><small>39 to 40</small> | 1.58<br><small>1.01 to 2.34</small> | 2.5 |
| LVT_NCH_8C5F0 | 5.76/0.94 | 27.8<br><small>16.4 to 44.5</small> | 653<br><small>558 to 731</small> | 490<br><small>381 to 570</small> | 158<br><small>146 to 174</small> | 40<br><small>40 to 40</small> | 1.58<br><small>1.02 to 2.34</small> | 2.2 |
| LVT_NCH_9C5F0 | 6.4/0.94 | 31.2<br><small>18.5 to 49.7</small> | 652<br><small>558 to 730</small> | 489<br><small>381 to 569</small> | 158<br><small>145 to 173</small> | 40<br><small>40 to 40</small> | 1.59<br><small>1.03 to 2.35</small> | 2.4 |
| LVT_NCH_10C5F0 | 7.04/0.94 | 34.6<br><small>20.7 to 55.0</small> | 651<br><small>557 to 730</small> | 488<br><small>380 to 568</small> | 157<br><small>144 to 172</small> | 40<br><small>40 to 41</small> | 1.60<br><small>1.04 to 2.36</small> | 2.3 |
| LVT_NCH_11C5F0 | 7.68/0.94 | 38.1<br><small>23.0 to 60.3</small> | 650<br><small>556 to 730</small> | 487<br><small>379 to 568</small> | 156<br><small>144 to 172</small> | 40<br><small>40 to 41</small> | 1.61<br><small>1.05 to 2.37</small> | 2.0 |

## $g_m/I_D$ = 15

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| LVT_NCH_2C5F0 | 1.92/0.94 | 2.91<br><small>1.01 to 5.54</small> | 569<br><small>444 to 660</small> | 497<br><small>381 to 582</small> | 100<br><small>95 to 102</small> | 39<br><small>39 to 39</small> | 0.830<br><small>0.341 to 1.37</small> | 4.6 |
| LVT_NCH_3C5F0 | 2.56/0.94 | 3.92<br><small>1.39 to 7.34</small> | 568<br><small>443 to 659</small> | 495<br><small>380 to 581</small> | 100<br><small>95 to 102</small> | 39<br><small>39 to 39</small> | 0.827<br><small>0.340 to 1.37</small> | 2.7 |
| LVT_NCH_4C5F0 | 3.2/0.94 | 4.93<br><small>1.77 to 9.15</small> | 567<br><small>442 to 658</small> | 495<br><small>379 to 580</small> | 100<br><small>95 to 102</small> | 39<br><small>39 to 39</small> | 0.826<br><small>0.339 to 1.36</small> | 3.1 |
| LVT_NCH_5C5F0 | 3.84/0.94 | 6.00<br><small>2.22 to 11.0</small> | 566<br><small>443 to 654</small> | 493<br><small>380 to 576</small> | 100<br><small>94 to 102</small> | 40<br><small>39 to 40</small> | 0.832<br><small>0.350 to 1.37</small> | 2.9 |
| LVT_NCH_6C5F0 | 4.48/0.94 | 7.08<br><small>2.69 to 12.9</small> | 565<br><small>445 to 652</small> | 491<br><small>381 to 573</small> | 100<br><small>94 to 101</small> | 40<br><small>40 to 40</small> | 0.837<br><small>0.359 to 1.37</small> | 3.2 |
| LVT_NCH_7C5F0 | 5.12/0.94 | 8.15<br><small>3.15 to 14.8</small> | 564<br><small>446 to 650</small> | 490<br><small>381 to 571</small> | 99<br><small>94 to 101</small> | 40<br><small>40 to 40</small> | 0.841<br><small>0.366 to 1.37</small> | 2.5 |
| LVT_NCH_8C5F0 | 5.76/0.94 | 9.22<br><small>3.61 to 16.7</small> | 563<br><small>447 to 648</small> | 490<br><small>381 to 570</small> | 99<br><small>94 to 101</small> | 40<br><small>40 to 40</small> | 0.843<br><small>0.371 to 1.38</small> | 2.2 |
| LVT_NCH_9C5F0 | 6.4/0.94 | 10.4<br><small>4.13 to 18.6</small> | 563<br><small>446 to 648</small> | 489<br><small>381 to 569</small> | 99<br><small>93 to 101</small> | 40<br><small>40 to 40</small> | 0.849<br><small>0.379 to 1.38</small> | 2.4 |
| LVT_NCH_10C5F0 | 7.04/0.94 | 11.5<br><small>4.69 to 20.6</small> | 562<br><small>446 to 648</small> | 488<br><small>380 to 568</small> | 99<br><small>93 to 101</small> | 40<br><small>40 to 40</small> | 0.857<br><small>0.389 to 1.39</small> | 2.3 |
| LVT_NCH_11C5F0 | 7.68/0.94 | 12.7<br><small>5.25 to 22.6</small> | 562<br><small>445 to 648</small> | 487<br><small>379 to 568</small> | 98<br><small>93 to 101</small> | 40<br><small>40 to 40</small> | 0.864<br><small>0.397 to 1.40</small> | 2.0 |

## $g_m/I_D$ = 20

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| LVT_NCH_2C5F0 | 1.92/0.94 | 0.723<br><small>0.018 to 1.93</small> | 490<br><small>260 to 596</small> | 497<br><small>381 to 582</small> | 62<br><small>54 to 63</small> | 39<br><small>38 to 39</small> | 0.301<br><small>0.011 to 0.675</small> | 4.6 |
| LVT_NCH_3C5F0 | 2.56/0.94 | 0.974<br><small>0.024 to 2.56</small> | 489<br><small>258 to 595</small> | 495<br><small>380 to 581</small> | 62<br><small>54 to 63</small> | 39<br><small>38 to 39</small> | 0.300<br><small>0.011 to 0.673</small> | 2.7 |
| LVT_NCH_4C5F0 | 3.2/0.94 | 1.23<br><small>0.031 to 3.19</small> | 488<br><small>257 to 594</small> | 495<br><small>379 to 580</small> | 62<br><small>54 to 63</small> | 39<br><small>38 to 39</small> | 0.300<br><small>0.011 to 0.673</small> | 3.1 |
| LVT_NCH_5C5F0 | 3.84/0.94 | 1.50<br><small>0.044 to 3.84</small> | 487<br><small>263 to 591</small> | 493<br><small>380 to 576</small> | 62<br><small>54 to 63</small> | 39<br><small>39 to 39</small> | 0.304<br><small>0.012 to 0.675</small> | 2.9 |
| LVT_NCH_6C5F0 | 4.48/0.94 | 1.78<br><small>0.058 to 4.50</small> | 486<br><small>267 to 588</small> | 491<br><small>381 to 573</small> | 62<br><small>54 to 62</small> | 39<br><small>39 to 39</small> | 0.307<br><small>0.014 to 0.678</small> | 3.2 |
| LVT_NCH_7C5F0 | 5.12/0.94 | 2.05<br><small>0.072 to 5.16</small> | 485<br><small>270 to 587</small> | 490<br><small>381 to 571</small> | 62<br><small>54 to 62</small> | 39<br><small>39 to 40</small> | 0.309<br><small>0.015 to 0.680</small> | 2.5 |
| LVT_NCH_8C5F0 | 5.76/0.94 | 2.33<br><small>0.086 to 5.81</small> | 485<br><small>273 to 585</small> | 490<br><small>381 to 570</small> | 62<br><small>54 to 62</small> | 40<br><small>39 to 40</small> | 0.311<br><small>0.016 to 0.681</small> | 2.1 |
| LVT_NCH_9C5F0 | 6.4/0.94 | 2.64<br><small>0.107 to 6.51</small> | 485<br><small>277 to 585</small> | 489<br><small>381 to 569</small> | 61<br><small>54 to 62</small> | 40<br><small>39 to 40</small> | 0.316<br><small>0.017 to 0.685</small> | 2.4 |
| LVT_NCH_10C5F0 | 7.04/0.94 | 2.97<br><small>0.131 to 7.24</small> | 485<br><small>280 to 585</small> | 488<br><small>380 to 568</small> | 61<br><small>54 to 62</small> | 40<br><small>39 to 40</small> | 0.321<br><small>0.019 to 0.691</small> | 2.2 |
| LVT_NCH_11C5F0 | 7.68/0.94 | 3.29<br><small>0.157 to 7.96</small> | 485<br><small>281 to 585</small> | 487<br><small>379 to 568</small> | 61<br><small>54 to 62</small> | 40<br><small>39 to 40</small> | 0.326<br><small>0.021 to 0.696</small> | 2.0 |
