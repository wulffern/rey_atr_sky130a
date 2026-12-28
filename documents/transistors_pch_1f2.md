---
layout: page
title: "PCH, short (1F2)"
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

The model has a flat part around $g_m/I_D$ = 15 to 17, so don't trust the numbers at 15 and 20 for these. See [All transistors](transistors.html).

## $g_m/I_D$ = 10

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| PCH_2C1F2 | 1.92/0.22 | 7.70<br><small>2.19 to 13.2</small> | 940<br><small>508 to 1159</small> | 809<br><small>562 to 995</small> | 161<br><small>99 to 171</small> | 33<br><small>30 to 35</small> | 5.19<br><small>2.01 to 8.95</small> | 12.8 |
| PCH_3C1F2 | 2.56/0.22 | 10.4<br><small>3.08 to 17.7</small> | 955<br><small>529 to 1176</small> | 824<br><small>575 to 1013</small> | 162<br><small>101 to 170</small> | 33<br><small>30 to 35</small> | 5.26<br><small>2.13 to 9.04</small> | 9.9 |
| PCH_4C1F2 | 3.2/0.22 | 14.6<br><small>6.29 to 24.5</small> | 977<br><small>622 to 1182</small> | 841<br><small>604 to 1022</small> | 170<br><small>128 to 172</small> | 33<br><small>30 to 35</small> | 5.87<br><small>3.07 to 10.2</small> | 8.6 |
| PCH_5C1F2 | 3.84/0.22 | 17.8<br><small>7.82 to 29.8</small> | 984<br><small>635 to 1188</small> | 847<br><small>612 to 1029</small> | 171<br><small>130 to 172</small> | 33<br><small>31 to 35</small> | 5.96<br><small>3.12 to 10.3</small> | 9.8 |
| PCH_6C1F2 | 4.48/0.22 | 20.8<br><small>9.09 to 34.6</small> | 988<br><small>638 to 1192</small> | 852<br><small>616 to 1033</small> | 171<br><small>130 to 172</small> | 33<br><small>31 to 35</small> | 5.97<br><small>3.13 to 10.4</small> | 9.2 |
| PCH_7C1F2 | 5.12/0.22 | 23.8<br><small>10.4 to 39.5</small> | 991<br><small>641 to 1195</small> | 855<br><small>619 to 1037</small> | 171<br><small>130 to 172</small> | 33<br><small>31 to 35</small> | 5.98<br><small>3.13 to 10.4</small> | 5.6 |
| PCH_8C1F2 | 5.76/0.22 | 26.8<br><small>11.6 to 44.4</small> | 994<br><small>643 to 1198</small> | 857<br><small>621 to 1039</small> | 171<br><small>130 to 172</small> | 33<br><small>31 to 35</small> | 5.98<br><small>3.14 to 10.4</small> | 7.1 |
| PCH_9C1F2 | 6.4/0.22 | 30.0<br><small>13.2 to 49.6</small> | 995<br><small>646 to 1200</small> | 859<br><small>622 to 1042</small> | 171<br><small>131 to 171</small> | 33<br><small>30 to 35</small> | 6.02<br><small>3.16 to 10.5</small> | 7.8 |
| PCH_10C1F2 | 7.04/0.22 | 33.2<br><small>14.8 to 55.1</small> | 996<br><small>649 to 1202</small> | 860<br><small>621 to 1043</small> | 170<br><small>132 to 171</small> | 32<br><small>30 to 34</small> | 6.06<br><small>3.20 to 10.6</small> | 6.7 |
| PCH_11C1F2 | 7.68/0.22 | 36.5<br><small>16.4 to 60.6</small> | 997<br><small>651 to 1203</small> | 860<br><small>620 to 1044</small> | 170<br><small>133 to 172</small> | 32<br><small>29 to 34</small> | 6.09<br><small>3.22 to 10.7</small> | 6.9 |

## $g_m/I_D$ = 15

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| PCH_2C1F2 * | 1.92/0.22 | 0.529<br><small>0.266 to 3.53</small> | 736<br><small>565 to 1070</small> | 809<br><small>679 to 995</small> | 61<br><small>61 to 104</small> | 33<br><small>31 to 36</small> | 0.692<br><small>0.361 to 3.89</small> | 12.9 |
| PCH_3C1F2 * | 2.56/0.22 | 0.791<br><small>&lt;0.01 to 4.75</small> | 758<br><small>45 to 1086</small> | 824<br><small>594 to 1013</small> | 63<br><small>59 to 104</small> | 33<br><small>31 to 36</small> | 0.766<br><small>0.011 to 3.96</small> | 9.2 |
| PCH_4C1F2 * | 3.2/0.22 | 1.93<br><small>0.010 to 7.19</small> | 819<br><small>103 to 1091</small> | 841<br><small>619 to 1022</small> | 78<br><small>61 to 105</small> | 33<br><small>31 to 36</small> | 1.38<br><small>0.012 to 4.71</small> | 8.8 |
| PCH_5C1F2 * | 3.84/0.22 | 2.44<br><small>0.012 to 8.80</small> | 828<br><small>114 to 1097</small> | 847<br><small>627 to 1029</small> | 79<br><small>61 to 105</small> | 33<br><small>31 to 36</small> | 1.44<br><small>0.013 to 4.82</small> | 9.5 |
| PCH_6C1F2 * | 4.48/0.22 | 2.84<br><small>0.014 to 10.3</small> | 832<br><small>118 to 1101</small> | 852<br><small>631 to 1033</small> | 79<br><small>61 to 105</small> | 33<br><small>31 to 36</small> | 1.44<br><small>0.013 to 4.83</small> | 9.1 |
| PCH_7C1F2 * | 5.12/0.22 | 3.25<br><small>0.016 to 11.7</small> | 835<br><small>121 to 1105</small> | 855<br><small>634 to 1037</small> | 79<br><small>61 to 105</small> | 33<br><small>31 to 36</small> | 1.44<br><small>0.013 to 4.83</small> | 5.5 |
| PCH_8C1F2 * | 5.76/0.22 | 3.66<br><small>0.019 to 13.2</small> | 838<br><small>123 to 1107</small> | 857<br><small>636 to 1039</small> | 79<br><small>61 to 105</small> | 33<br><small>31 to 36</small> | 1.44<br><small>0.013 to 4.84</small> | 6.8 |
| PCH_9C1F2 | 6.4/0.22 | 4.05<br><small>0.012 to 14.8</small> | 839<br><small>31 to 1110</small> | 859<br><small>622 to 1042</small> | 79<br><small>61 to 105</small> | 33<br><small>30 to 35</small> | 1.44<br><small>&lt;0.01 to 4.89</small> | 7.8 |
| PCH_10C1F2 | 7.04/0.22 | 4.43<br><small>0.013 to 16.5</small> | 839<br><small>36 to 1111</small> | 860<br><small>621 to 1043</small> | 79<br><small>61 to 105</small> | 32<br><small>30 to 35</small> | 1.43<br><small>&lt;0.01 to 4.96</small> | 6.5 |
| PCH_11C1F2 | 7.68/0.22 | 4.80<br><small>0.015 to 18.2</small> | 838<br><small>40 to 1112</small> | 860<br><small>620 to 1044</small> | 78<br><small>61 to 105</small> | 32<br><small>29 to 34</small> | 1.42<br><small>&lt;0.01 to 5.02</small> | 6.9 |

\* Does not get to this $g_m/I_D$ in every corner at 125 C, and those corners are not in the range.

## $g_m/I_D$ = 20

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| PCH_2C1F2 * | 1.92/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.518</small> | 408<br><small>223 to 976</small> | 809<br><small>679 to 995</small> | 44<br><small>35 to 59</small> | 33<br><small>30 to 36</small> | &lt;0.01<br><small>&lt;0.01 to 0.769</small> | 13.1 |
| PCH_3C1F2 * | 2.56/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.699</small> | 424<br><small>238 to 991</small> | 824<br><small>696 to 1013</small> | 44<br><small>35 to 59</small> | 33<br><small>30 to 36</small> | &lt;0.01<br><small>&lt;0.01 to 0.766</small> | 9.4 |
| PCH_4C1F2 * | 3.2/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.478</small> | 442<br><small>280 to 959</small> | 841<br><small>705 to 1022</small> | 46<br><small>36 to 60</small> | 33<br><small>30 to 36</small> | &lt;0.01<br><small>&lt;0.01 to 0.447</small> | 9.6 |
| PCH_5C1F2 * | 3.84/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.467</small> | 449<br><small>290 to 954</small> | 847<br><small>711 to 1029</small> | 46<br><small>36 to 60</small> | 33<br><small>31 to 36</small> | &lt;0.01<br><small>&lt;0.01 to 0.370</small> | 9.4 |
| PCH_6C1F2 * | 4.48/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.548</small> | 453<br><small>294 to 958</small> | 852<br><small>715 to 1033</small> | 46<br><small>36 to 60</small> | 33<br><small>31 to 36</small> | &lt;0.01<br><small>&lt;0.01 to 0.370</small> | 9.3 |
| PCH_7C1F2 * | 5.12/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.628</small> | 456<br><small>296 to 961</small> | 855<br><small>719 to 1037</small> | 46<br><small>36 to 60</small> | 33<br><small>31 to 36</small> | &lt;0.01<br><small>&lt;0.01 to 0.370</small> | 5.7 |
| PCH_8C1F2 * | 5.76/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.708</small> | 459<br><small>298 to 964</small> | 857<br><small>721 to 1039</small> | 46<br><small>36 to 60</small> | 33<br><small>31 to 36</small> | &lt;0.01<br><small>&lt;0.01 to 0.370</small> | 6.6 |
| PCH_9C1F2 * | 6.4/0.22 | &lt;0.01<br><small>&lt;0.01 to 0.801</small> | 467<br><small>304 to 967</small> | 859<br><small>723 to 1042</small> | 46<br><small>36 to 60</small> | 33<br><small>30 to 35</small> | &lt;0.01<br><small>&lt;0.01 to 0.375</small> | 8.0 |
| PCH_10C1F2 * | 7.04/0.22 | 0.013<br><small>&lt;0.01 to 0.903</small> | 477<br><small>310 to 969</small> | 860<br><small>723 to 1043</small> | 46<br><small>36 to 60</small> | 32<br><small>30 to 35</small> | &lt;0.01<br><small>&lt;0.01 to 0.382</small> | 6.5 |
| PCH_11C1F2 * | 7.68/0.22 | 0.016<br><small>&lt;0.01 to 1.01</small> | 485<br><small>316 to 971</small> | 860<br><small>723 to 1044</small> | 46<br><small>36 to 60</small> | 32<br><small>29 to 34</small> | 0.010<br><small>&lt;0.01 to 0.389</small> | 7.3 |

\* Does not get to this $g_m/I_D$ in every corner at 125 C, and those corners are not in the range.
