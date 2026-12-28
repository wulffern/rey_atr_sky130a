---
layout: page
title: "PCH, long (5F0)"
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
| PCH_2C5F0 | 1.92/0.94 | 2.33<br><small>1.14 to 3.94</small> | 1106<br><small>849 to 1268</small> | 956<br><small>753 to 1097</small> | 182<br><small>164 to 185</small> | 58<br><small>58 to 59</small> | 0.415<br><small>0.236 to 0.621</small> | 4.5 |
| PCH_3C5F0 | 2.56/0.94 | 3.12<br><small>1.56 to 5.17</small> | 1121<br><small>864 to 1286</small> | 971<br><small>767 to 1114</small> | 182<br><small>164 to 185</small> | 58<br><small>58 to 58</small> | 0.415<br><small>0.238 to 0.617</small> | 4.4 |
| PCH_4C5F0 | 3.2/0.94 | 3.86<br><small>2.12 to 5.87</small> | 1138<br><small>901 to 1293</small> | 982<br><small>796 to 1117</small> | 175<br><small>161 to 179</small> | 55<br><small>54 to 55</small> | 0.396<br><small>0.249 to 0.548</small> | 4.0 |
| PCH_5C5F0 | 3.84/0.94 | 4.61<br><small>2.57 to 6.94</small> | 1145<br><small>910 to 1299</small> | 988<br><small>804 to 1122</small> | 174<br><small>161 to 178</small> | 54<br><small>54 to 54</small> | 0.393<br><small>0.249 to 0.541</small> | 3.4 |
| PCH_6C5F0 | 4.48/0.94 | 5.38<br><small>3.01 to 8.07</small> | 1149<br><small>914 to 1303</small> | 992<br><small>807 to 1127</small> | 174<br><small>161 to 178</small> | 54<br><small>54 to 54</small> | 0.393<br><small>0.249 to 0.541</small> | 2.9 |
| PCH_7C5F0 | 5.12/0.94 | 6.15<br><small>3.46 to 9.20</small> | 1152<br><small>916 to 1307</small> | 995<br><small>810 to 1130</small> | 174<br><small>161 to 178</small> | 54<br><small>54 to 54</small> | 0.393<br><small>0.249 to 0.541</small> | 2.8 |
| PCH_8C5F0 | 5.76/0.94 | 6.92<br><small>3.90 to 10.3</small> | 1154<br><small>918 to 1309</small> | 997<br><small>812 to 1133</small> | 174<br><small>160 to 178</small> | 54<br><small>54 to 54</small> | 0.393<br><small>0.249 to 0.541</small> | 3.0 |
| PCH_9C5F0 | 6.4/0.94 | 7.79<br><small>4.38 to 11.8</small> | 1158<br><small>921 to 1315</small> | 1002<br><small>815 to 1139</small> | 175<br><small>161 to 180</small> | 54<br><small>54 to 54</small> | 0.399<br><small>0.252 to 0.557</small> | 2.5 |
| PCH_10C5F0 | 7.04/0.94 | 8.70<br><small>4.84 to 13.4</small> | 1161<br><small>923 to 1320</small> | 1006<br><small>818 to 1146</small> | 176<br><small>163 to 181</small> | 55<br><small>54 to 55</small> | 0.407<br><small>0.254 to 0.579</small> | 2.0 |
| PCH_11C5F0 | 7.68/0.94 | 9.59<br><small>5.31 to 15.0</small> | 1164<br><small>925 to 1325</small> | 1010<br><small>821 to 1152</small> | 177<br><small>163 to 183</small> | 55<br><small>55 to 55</small> | 0.413<br><small>0.256 to 0.597</small> | 2.1 |

## $g_m/I_D$ = 15

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| PCH_2C5F0 | 1.92/0.94 | 0.525<br><small>0.025 to 1.41</small> | 987<br><small>531 to 1180</small> | 956<br><small>753 to 1097</small> | 101<br><small>64 to 119</small> | 61<br><small>60 to 61</small> | 0.161<br><small>0.011 to 0.358</small> | 4.5 |
| PCH_3C5F0 | 2.56/0.94 | 0.708<br><small>0.030 to 1.85</small> | 1003<br><small>540 to 1198</small> | 971<br><small>767 to 1114</small> | 101<br><small>64 to 119</small> | 61<br><small>59 to 61</small> | 0.162<br><small>0.011 to 0.355</small> | 4.4 |
| PCH_4C5F0 | 3.2/0.94 | 0.966<br><small>0.018 to 2.10</small> | 1027<br><small>514 to 1208</small> | 982<br><small>796 to 1117</small> | 100<br><small>59 to 115</small> | 57<br><small>55 to 57</small> | 0.168<br><small>&lt;0.01 to 0.315</small> | 4.0 |
| PCH_5C5F0 | 3.84/0.94 | 1.17<br><small>0.019 to 2.49</small> | 1034<br><small>515 to 1214</small> | 988<br><small>804 to 1122</small> | 100<br><small>58 to 114</small> | 56<br><small>54 to 57</small> | 0.168<br><small>&lt;0.01 to 0.311</small> | 3.4 |
| PCH_6C5F0 | 4.48/0.94 | 1.36<br><small>0.022 to 2.89</small> | 1038<br><small>519 to 1219</small> | 992<br><small>807 to 1127</small> | 100<br><small>58 to 114</small> | 56<br><small>54 to 57</small> | 0.168<br><small>&lt;0.01 to 0.311</small> | 2.8 |
| PCH_7C5F0 | 5.12/0.94 | 1.56<br><small>0.026 to 3.30</small> | 1042<br><small>522 to 1222</small> | 995<br><small>810 to 1130</small> | 100<br><small>58 to 114</small> | 56<br><small>54 to 57</small> | 0.168<br><small>&lt;0.01 to 0.311</small> | 2.8 |
| PCH_8C5F0 | 5.76/0.94 | 1.75<br><small>0.029 to 3.71</small> | 1044<br><small>524 to 1225</small> | 997<br><small>812 to 1133</small> | 100<br><small>58 to 114</small> | 56<br><small>54 to 57</small> | 0.168<br><small>&lt;0.01 to 0.311</small> | 2.9 |
| PCH_9C5F0 | 6.4/0.94 | 1.94<br><small>0.035 to 4.23</small> | 1046<br><small>534 to 1230</small> | 1002<br><small>815 to 1139</small> | 100<br><small>59 to 115</small> | 56<br><small>55 to 57</small> | 0.169<br><small>&lt;0.01 to 0.321</small> | 2.5 |
| PCH_10C5F0 | 7.04/0.94 | 2.13<br><small>0.045 to 4.81</small> | 1048<br><small>548 to 1235</small> | 1006<br><small>818 to 1146</small> | 100<br><small>60 to 116</small> | 57<br><small>55 to 57</small> | 0.169<br><small>&lt;0.01 to 0.334</small> | 2.0 |
| PCH_11C5F0 | 7.68/0.94 | 2.31<br><small>0.055 to 5.39</small> | 1050<br><small>559 to 1239</small> | 1010<br><small>821 to 1152</small> | 100<br><small>60 to 117</small> | 57<br><small>55 to 57</small> | 0.169<br><small>&lt;0.01 to 0.344</small> | 2.2 |

## $g_m/I_D$ = 20

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| PCH_2C5F0 | 1.92/0.94 | &lt;0.01<br><small>&lt;0.01 to 0.390</small> | 706<br><small>330 to 1100</small> | 956<br><small>753 to 1097</small> | 47<br><small>47 to 73</small> | 61<br><small>61 to 63</small> | &lt;0.01<br><small>&lt;0.01 to 0.148</small> | 4.7 |
| PCH_3C5F0 | 2.56/0.94 | &lt;0.01<br><small>&lt;0.01 to 0.517</small> | 720<br><small>342 to 1118</small> | 971<br><small>767 to 1114</small> | 46<br><small>46 to 73</small> | 61<br><small>61 to 62</small> | &lt;0.01<br><small>&lt;0.01 to 0.148</small> | 4.6 |
| PCH_4C5F0 | 3.2/0.94 | &lt;0.01<br><small>&lt;0.01 to 0.635</small> | 720<br><small>347 to 1139</small> | 982<br><small>796 to 1117</small> | 43<br><small>43 to 72</small> | 57<br><small>57 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.140</small> | 4.3 |
| PCH_5C5F0 | 3.84/0.94 | &lt;0.01<br><small>&lt;0.01 to 0.757</small> | 724<br><small>351 to 1146</small> | 988<br><small>804 to 1122</small> | 43<br><small>43 to 72</small> | 56<br><small>56 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.139</small> | 3.8 |
| PCH_6C5F0 | 4.48/0.94 | &lt;0.01<br><small>&lt;0.01 to 0.881</small> | 728<br><small>355 to 1151</small> | 992<br><small>807 to 1127</small> | 43<br><small>43 to 72</small> | 56<br><small>56 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.139</small> | 2.8 |
| PCH_7C5F0 | 5.12/0.94 | &lt;0.01<br><small>&lt;0.01 to 1.01</small> | 731<br><small>357 to 1154</small> | 995<br><small>810 to 1130</small> | 43<br><small>43 to 72</small> | 56<br><small>56 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.139</small> | 3.0 |
| PCH_8C5F0 | 5.76/0.94 | &lt;0.01<br><small>&lt;0.01 to 1.13</small> | 734<br><small>360 to 1157</small> | 997<br><small>812 to 1133</small> | 43<br><small>43 to 72</small> | 56<br><small>56 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.139</small> | 3.1 |
| PCH_9C5F0 | 6.4/0.94 | &lt;0.01<br><small>&lt;0.01 to 1.28</small> | 744<br><small>368 to 1161</small> | 1002<br><small>815 to 1139</small> | 43<br><small>43 to 72</small> | 56<br><small>56 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.143</small> | 2.8 |
| PCH_10C5F0 | 7.04/0.94 | 0.013<br><small>&lt;0.01 to 1.45</small> | 756<br><small>379 to 1164</small> | 1006<br><small>818 to 1146</small> | 44<br><small>44 to 73</small> | 56<br><small>56 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.148</small> | 2.1 |
| PCH_11C5F0 | 7.68/0.94 | 0.017<br><small>&lt;0.01 to 1.61</small> | 767<br><small>388 to 1167</small> | 1010<br><small>821 to 1152</small> | 44<br><small>44 to 74</small> | 56<br><small>56 to 58</small> | &lt;0.01<br><small>&lt;0.01 to 0.151</small> | 2.3 |
