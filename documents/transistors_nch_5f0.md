---
layout: page
title: "NCH, long (5F0)"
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
| NCH_2C5F0 | 1.92/0.94 | 8.44<br><small>4.59 to 14.4</small> | 770<br><small>652 to 871</small> | 617<br><small>497 to 709</small> | 169<br><small>159 to 184</small> | 44<br><small>44 to 44</small> | 1.42<br><small>0.879 to 2.17</small> | 3.1 |
| NCH_3C5F0 | 2.56/0.94 | 11.4<br><small>6.36 to 19.2</small> | 768<br><small>652 to 868</small> | 615<br><small>495 to 705</small> | 169<br><small>159 to 183</small> | 44<br><small>44 to 44</small> | 1.45<br><small>0.897 to 2.20</small> | 2.4 |
| NCH_4C5F0 | 3.2/0.94 | 15.5<br><small>8.99 to 25.3</small> | 772<br><small>670 to 859</small> | 607<br><small>494 to 693</small> | 168<br><small>156 to 182</small> | 46<br><small>46 to 46</small> | 1.54<br><small>0.994 to 2.29</small> | 2.2 |
| NCH_5C5F0 | 3.84/0.94 | 19.0<br><small>11.1 to 30.6</small> | 772<br><small>673 to 857</small> | 605<br><small>494 to 690</small> | 168<br><small>156 to 182</small> | 46<br><small>46 to 47</small> | 1.57<br><small>1.01 to 2.31</small> | 2.3 |
| NCH_6C5F0 | 4.48/0.94 | 22.3<br><small>13.1 to 35.7</small> | 772<br><small>673 to 857</small> | 605<br><small>493 to 689</small> | 167<br><small>156 to 182</small> | 46<br><small>46 to 47</small> | 1.58<br><small>1.02 to 2.32</small> | 1.9 |
| NCH_7C5F0 | 5.12/0.94 | 25.5<br><small>15.1 to 40.7</small> | 771<br><small>672 to 856</small> | 604<br><small>493 to 689</small> | 167<br><small>156 to 182</small> | 46<br><small>46 to 47</small> | 1.58<br><small>1.02 to 2.33</small> | 1.8 |
| NCH_8C5F0 | 5.76/0.94 | 28.8<br><small>17.1 to 45.8</small> | 771<br><small>672 to 856</small> | 604<br><small>492 to 689</small> | 167<br><small>156 to 182</small> | 46<br><small>46 to 47</small> | 1.58<br><small>1.02 to 2.33</small> | 1.8 |
| NCH_9C5F0 | 6.4/0.94 | 31.8<br><small>19.0 to 50.3</small> | 770<br><small>672 to 855</small> | 602<br><small>490 to 687</small> | 167<br><small>155 to 181</small> | 46<br><small>46 to 47</small> | 1.57<br><small>1.02 to 2.30</small> | 1.5 |
| NCH_10C5F0 | 7.04/0.94 | 34.8<br><small>21.0 to 54.4</small> | 769<br><small>671 to 853</small> | 600<br><small>487 to 685</small> | 165<br><small>154 to 180</small> | 46<br><small>46 to 47</small> | 1.55<br><small>1.01 to 2.25</small> | 1.4 |
| NCH_11C5F0 | 7.68/0.94 | 37.7<br><small>23.0 to 58.6</small> | 769<br><small>671 to 852</small> | 598<br><small>484 to 683</small> | 165<br><small>153 to 180</small> | 46<br><small>46 to 47</small> | 1.53<br><small>1.01 to 2.21</small> | 1.3 |

## $g_m/I_D$ = 15

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| NCH_2C5F0 | 1.92/0.94 | 2.52<br><small>0.975 to 5.12</small> | 672<br><small>531 to 786</small> | 617<br><small>497 to 709</small> | 104<br><small>102 to 108</small> | 44<br><small>44 to 44</small> | 0.687<br><small>0.312 to 1.21</small> | 3.4 |
| NCH_3C5F0 | 2.56/0.94 | 3.44<br><small>1.35 to 6.86</small> | 671<br><small>532 to 783</small> | 615<br><small>495 to 705</small> | 104<br><small>102 to 108</small> | 44<br><small>44 to 45</small> | 0.702<br><small>0.320 to 1.23</small> | 2.7 |
| NCH_4C5F0 | 3.2/0.94 | 5.06<br><small>1.95 to 9.39</small> | 681<br><small>556 to 776</small> | 607<br><small>494 to 693</small> | 107<br><small>103 to 107</small> | 47<br><small>47 to 47</small> | 0.805<br><small>0.359 to 1.33</small> | 2.6 |
| NCH_5C5F0 | 3.84/0.94 | 6.28<br><small>2.42 to 11.5</small> | 682<br><small>560 to 775</small> | 605<br><small>494 to 690</small> | 108<br><small>103 to 108</small> | 48<br><small>47 to 48</small> | 0.829<br><small>0.365 to 1.35</small> | 2.6 |
| NCH_6C5F0 | 4.48/0.94 | 7.36<br><small>2.85 to 13.4</small> | 682<br><small>559 to 774</small> | 605<br><small>493 to 689</small> | 108<br><small>103 to 108</small> | 48<br><small>47 to 48</small> | 0.831<br><small>0.366 to 1.36</small> | 2.1 |
| NCH_7C5F0 | 5.12/0.94 | 8.43<br><small>3.27 to 15.3</small> | 681<br><small>559 to 774</small> | 604<br><small>493 to 689</small> | 108<br><small>103 to 108</small> | 48<br><small>47 to 48</small> | 0.833<br><small>0.367 to 1.36</small> | 2.2 |
| NCH_8C5F0 | 5.76/0.94 | 9.50<br><small>3.70 to 17.2</small> | 681<br><small>559 to 774</small> | 604<br><small>492 to 689</small> | 108<br><small>103 to 108</small> | 48<br><small>47 to 48</small> | 0.835<br><small>0.367 to 1.36</small> | 2.0 |
| NCH_9C5F0 | 6.4/0.94 | 10.5<br><small>4.08 to 18.8</small> | 681<br><small>558 to 772</small> | 602<br><small>490 to 687</small> | 107<br><small>102 to 107</small> | 47<br><small>47 to 47</small> | 0.830<br><small>0.362 to 1.34</small> | 1.7 |
| NCH_10C5F0 | 7.04/0.94 | 11.6<br><small>4.44 to 20.4</small> | 680<br><small>557 to 771</small> | 600<br><small>487 to 685</small> | 106<br><small>101 to 106</small> | 47<br><small>47 to 47</small> | 0.821<br><small>0.354 to 1.32</small> | 1.7 |
| NCH_11C5F0 | 7.68/0.94 | 12.6<br><small>4.79 to 22.0</small> | 680<br><small>556 to 770</small> | 598<br><small>484 to 683</small> | 105<br><small>99 to 105</small> | 47<br><small>46 to 47</small> | 0.814<br><small>0.348 to 1.29</small> | 1.5 |

## $g_m/I_D$ = 20

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| NCH_2C5F0 | 1.92/0.94 | 0.459<br><small>0.020 to 1.43</small> | 575<br><small>319 to 712</small> | 617<br><small>497 to 709</small> | 62<br><small>59 to 66</small> | 43<br><small>43 to 44</small> | 0.191<br><small>0.012 to 0.488</small> | 4.2 |
| NCH_3C5F0 | 2.56/0.94 | 0.638<br><small>0.026 to 1.95</small> | 575<br><small>318 to 709</small> | 615<br><small>495 to 705</small> | 62<br><small>59 to 66</small> | 44<br><small>43 to 44</small> | 0.199<br><small>0.012 to 0.502</small> | 3.3 |
| NCH_4C5F0 * | 3.2/0.94 | 1.15<br><small>0.037 to 3.14</small> | 597<br><small>320 to 711</small> | 607<br><small>494 to 693</small> | 66<br><small>58 to 69</small> | 47<br><small>46 to 47</small> | 0.270<br><small>0.012 to 0.624</small> | 3.2 |
| NCH_5C5F0 * | 3.84/0.94 | 1.48<br><small>0.040 to 3.95</small> | 600<br><small>319 to 711</small> | 605<br><small>494 to 690</small> | 67<br><small>57 to 69</small> | 47<br><small>46 to 47</small> | 0.286<br><small>0.011 to 0.654</small> | 3.3 |
| NCH_6C5F0 * | 4.48/0.94 | 1.73<br><small>0.046 to 4.60</small> | 600<br><small>319 to 710</small> | 605<br><small>493 to 689</small> | 67<br><small>57 to 69</small> | 47<br><small>46 to 47</small> | 0.287<br><small>0.011 to 0.656</small> | 2.5 |
| NCH_7C5F0 * | 5.12/0.94 | 1.98<br><small>0.053 to 5.25</small> | 599<br><small>318 to 710</small> | 604<br><small>493 to 689</small> | 67<br><small>57 to 69</small> | 47<br><small>46 to 47</small> | 0.287<br><small>0.011 to 0.657</small> | 2.8 |
| NCH_8C5F0 * | 5.76/0.94 | 2.23<br><small>0.059 to 5.91</small> | 599<br><small>318 to 710</small> | 604<br><small>492 to 689</small> | 67<br><small>57 to 69</small> | 47<br><small>46 to 47</small> | 0.288<br><small>0.011 to 0.658</small> | 2.5 |
| NCH_9C5F0 * | 6.4/0.94 | 2.47<br><small>0.059 to 6.52</small> | 598<br><small>311 to 709</small> | 602<br><small>490 to 687</small> | 66<br><small>56 to 69</small> | 47<br><small>46 to 47</small> | 0.286<br><small>&lt;0.01 to 0.652</small> | 2.1 |
| NCH_10C5F0 * | 7.04/0.94 | 2.71<br><small>0.054 to 7.11</small> | 598<br><small>302 to 708</small> | 600<br><small>487 to 685</small> | 65<br><small>55 to 68</small> | 46<br><small>45 to 47</small> | 0.282<br><small>&lt;0.01 to 0.644</small> | 2.1 |
| NCH_11C5F0 * | 7.68/0.94 | 2.95<br><small>0.051 to 7.71</small> | 597<br><small>293 to 707</small> | 598<br><small>484 to 683</small> | 64<br><small>55 to 68</small> | 46<br><small>45 to 46</small> | 0.279<br><small>&lt;0.01 to 0.638</small> | 1.8 |

\* Does not get to this $g_m/I_D$ in every corner at 125 C, and those corners are not in the range.
