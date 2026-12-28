---
layout: page
title: "NCH, short (1F2)"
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
| NCH_2C1F2 | 1.92/0.22 | 31.4<br><small>14.5 to 54.3</small> | 832<br><small>686 to 971</small> | 723<br><small>584 to 830</small> | 122<br><small>100 to 146</small> | 34<br><small>32 to 36</small> | 22.3<br><small>10.4 to 38.3</small> | 7.2 |
| NCH_3C1F2 | 2.56/0.22 | 42.3<br><small>21.0 to 69.8</small> | 821<br><small>675 to 962</small> | 709<br><small>563 to 821</small> | 124<br><small>101 to 148</small> | 34<br><small>32 to 36</small> | 22.6<br><small>11.1 to 37.5</small> | 6.1 |
| NCH_4C1F2 | 3.2/0.22 | 59.7<br><small>33.1 to 90.0</small> | 820<br><small>694 to 940</small> | 673<br><small>528 to 787</small> | 139<br><small>116 to 162</small> | 34<br><small>32 to 38</small> | 25.3<br><small>13.8 to 38.7</small> | 5.4 |
| NCH_5C1F2 | 3.84/0.22 | 74.1<br><small>42.7 to 109</small> | 819<br><small>696 to 934</small> | 666<br><small>523 to 780</small> | 140<br><small>117 to 163</small> | 34<br><small>32 to 38</small> | 26.2<br><small>14.7 to 39.4</small> | 5.1 |
| NCH_6C1F2 | 4.48/0.22 | 87.8<br><small>51.0 to 129</small> | 823<br><small>703 to 934</small> | 669<br><small>529 to 779</small> | 140<br><small>116 to 164</small> | 34<br><small>32 to 38</small> | 26.6<br><small>15.0 to 39.9</small> | 5.0 |
| NCH_7C1F2 | 5.12/0.22 | 102<br><small>59.2 to 149</small> | 827<br><small>711 to 935</small> | 672<br><small>535 to 779</small> | 140<br><small>116 to 165</small> | 34<br><small>32 to 38</small> | 26.9<br><small>15.1 to 40.5</small> | 4.4 |
| NCH_8C1F2 | 5.76/0.22 | 116<br><small>67.3 to 169</small> | 831<br><small>717 to 935</small> | 674<br><small>540 to 779</small> | 140<br><small>115 to 166</small> | 34<br><small>32 to 38</small> | 27.1<br><small>15.2 to 40.9</small> | 3.9 |
| NCH_9C1F2 | 6.4/0.22 | 131<br><small>76.4 to 189</small> | 830<br><small>717 to 933</small> | 671<br><small>537 to 777</small> | 140<br><small>115 to 166</small> | 34<br><small>31 to 37</small> | 27.6<br><small>15.5 to 41.5</small> | 4.3 |
| NCH_10C1F2 | 7.04/0.22 | 147<br><small>86.0 to 211</small> | 828<br><small>715 to 930</small> | 666<br><small>531 to 773</small> | 140<br><small>114 to 167</small> | 34<br><small>31 to 37</small> | 28.2<br><small>15.8 to 42.1</small> | 4.2 |
| NCH_11C1F2 | 7.68/0.22 | 163<br><small>95.6 to 233</small> | 827<br><small>713 to 927</small> | 662<br><small>525 to 770</small> | 140<br><small>113 to 167</small> | 33<br><small>30 to 37</small> | 28.7<br><small>16.1 to 42.6</small> | 4.3 |

## $g_m/I_D$ = 15

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| NCH_2C1F2 | 1.92/0.22 | 8.06<br><small>2.63 to 18.3</small> | 723<br><small>542 to 888</small> | 723<br><small>584 to 830</small> | 71<br><small>63 to 84</small> | 34<br><small>33 to 36</small> | 9.43<br><small>3.18 to 20.6</small> | 7.8 |
| NCH_3C1F2 | 2.56/0.22 | 10.8<br><small>3.51 to 23.0</small> | 712<br><small>519 to 874</small> | 709<br><small>563 to 821</small> | 72<br><small>63 to 82</small> | 34<br><small>33 to 36</small> | 9.52<br><small>3.22 to 19.9</small> | 6.3 |
| NCH_4C1F2 | 3.2/0.22 | 18.4<br><small>5.97 to 34.0</small> | 725<br><small>551 to 854</small> | 673<br><small>528 to 787</small> | 90<br><small>81 to 90</small> | 35<br><small>32 to 37</small> | 12.5<br><small>4.13 to 23.0</small> | 6.2 |
| NCH_5C1F2 | 3.84/0.22 | 23.4<br><small>7.18 to 42.3</small> | 726<br><small>557 to 848</small> | 666<br><small>523 to 780</small> | 92<br><small>83 to 92</small> | 35<br><small>32 to 38</small> | 13.2<br><small>4.13 to 23.9</small> | 5.8 |
| NCH_6C1F2 | 4.48/0.22 | 28.2<br><small>8.36 to 50.6</small> | 731<br><small>567 to 849</small> | 669<br><small>529 to 779</small> | 92<br><small>83 to 92</small> | 35<br><small>32 to 38</small> | 13.6<br><small>4.09 to 24.6</small> | 5.6 |
| NCH_7C1F2 | 5.12/0.22 | 33.3<br><small>9.60 to 59.3</small> | 737<br><small>579 to 851</small> | 672<br><small>535 to 779</small> | 93<br><small>83 to 93</small> | 35<br><small>32 to 38</small> | 14.0<br><small>4.09 to 25.3</small> | 4.8 |
| NCH_8C1F2 | 5.76/0.22 | 38.3<br><small>10.8 to 68.1</small> | 742<br><small>587 to 852</small> | 674<br><small>540 to 779</small> | 93<br><small>83 to 93</small> | 35<br><small>32 to 38</small> | 14.3<br><small>4.08 to 25.8</small> | 4.5 |
| NCH_9C1F2 | 6.4/0.22 | 43.9<br><small>12.0 to 77.5</small> | 742<br><small>587 to 851</small> | 671<br><small>537 to 777</small> | 94<br><small>83 to 94</small> | 34<br><small>32 to 37</small> | 14.7<br><small>4.06 to 26.5</small> | 5.1 |
| NCH_10C1F2 | 7.04/0.22 | 49.8<br><small>13.2 to 87.4</small> | 741<br><small>583 to 849</small> | 666<br><small>531 to 773</small> | 94<br><small>83 to 94</small> | 34<br><small>31 to 37</small> | 15.2<br><small>4.03 to 27.2</small> | 5.1 |
| NCH_11C1F2 | 7.68/0.22 | 55.7<br><small>14.3 to 97.5</small> | 740<br><small>580 to 847</small> | 662<br><small>525 to 770</small> | 95<br><small>83 to 95</small> | 34<br><small>31 to 36</small> | 15.5<br><small>3.99 to 27.8</small> | 5.0 |

## $g_m/I_D$ = 20

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| NCH_2C1F2 * | 1.92/0.22 | 1.47<br><small>0.085 to 4.55</small> | 625<br><small>339 to 800</small> | 723<br><small>604 to 830</small> | 48<br><small>41 to 58</small> | 35<br><small>34 to 37</small> | 2.65<br><small>0.205 to 7.67</small> | 9.6 |
| NCH_3C1F2 * | 2.56/0.22 | 1.81<br><small>0.089 to 5.74</small> | 609<br><small>440 to 776</small> | 709<br><small>676 to 821</small> | 48<br><small>42 to 56</small> | 35<br><small>33 to 37</small> | 2.46<br><small>0.146 to 7.38</small> | 7.4 |
| NCH_4C1F2 * | 3.2/0.22 | 2.89<br><small>2.89 to 10.1</small> | 620<br><small>620 to 775</small> | 673<br><small>657 to 787</small> | 54<br><small>54 to 54</small> | 34<br><small>32 to 37</small> | 2.96<br><small>2.96 to 9.74</small> | 7.8 |
| NCH_5C1F2 * | 3.84/0.22 | 3.67<br><small>3.67 to 13.3</small> | 621<br><small>621 to 772</small> | 666<br><small>656 to 780</small> | 54<br><small>54 to 56</small> | 34<br><small>32 to 37</small> | 3.11<br><small>3.11 to 10.7</small> | 6.9 |
| NCH_6C1F2 * | 4.48/0.22 | 4.60<br><small>4.60 to 16.5</small> | 629<br><small>629 to 775</small> | 669<br><small>663 to 779</small> | 55<br><small>55 to 57</small> | 34<br><small>32 to 37</small> | 3.32<br><small>3.32 to 11.3</small> | 6.7 |
| NCH_7C1F2 * | 5.12/0.22 | 5.69<br><small>5.69 to 20.0</small> | 638<br><small>638 to 779</small> | 672<br><small>669 to 779</small> | 56<br><small>56 to 58</small> | 34<br><small>32 to 37</small> | 3.56<br><small>3.56 to 12.0</small> | 5.6 |
| NCH_8C1F2 * | 5.76/0.22 | 6.78<br><small>6.78 to 23.6</small> | 644<br><small>644 to 782</small> | 674<br><small>674 to 779</small> | 56<br><small>56 to 59</small> | 34<br><small>32 to 37</small> | 3.75<br><small>3.75 to 12.6</small> | 5.5 |
| NCH_9C1F2 * | 6.4/0.22 | 7.84<br><small>7.84 to 27.5</small> | 645<br><small>645 to 782</small> | 671<br><small>671 to 777</small> | 57<br><small>57 to 59</small> | 34<br><small>32 to 37</small> | 3.89<br><small>3.89 to 13.2</small> | 6.0 |
| NCH_10C1F2 * | 7.04/0.22 | 8.85<br><small>8.85 to 31.7</small> | 643<br><small>643 to 782</small> | 666<br><small>666 to 773</small> | 57<br><small>57 to 60</small> | 34<br><small>31 to 37</small> | 3.98<br><small>3.98 to 13.8</small> | 6.1 |
| NCH_11C1F2 * | 7.68/0.22 | 9.84<br><small>9.84 to 35.9</small> | 642<br><small>642 to 782</small> | 662<br><small>662 to 770</small> | 57<br><small>57 to 60</small> | 33<br><small>31 to 36</small> | 4.05<br><small>4.05 to 14.4</small> | 5.9 |

\* Does not get to this $g_m/I_D$ in every corner at 125 C, and those corners are not in the range.
