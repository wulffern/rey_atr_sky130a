---
layout: page
title: "LVT PCH, long (5F0)"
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
| LVT_PCH_2C5F0 | 1.92/0.94 | 1.21<br><small>0.596 to 2.25</small> | 521<br><small>119 to 845</small> | 380<br><small>7 to 687</small> | 149<br><small>140 to 161</small> | 36<br><small>36 to 37</small> | 0.280<br><small>0.143 to 0.491</small> | 10.1 |
| LVT_PCH_3C5F0 | 2.56/0.94 | 1.76<br><small>0.884 to 3.23</small> | 540<br><small>155 to 853</small> | 398<br><small>22 to 696</small> | 150<br><small>145 to 161</small> | 37<br><small>37 to 37</small> | 0.305<br><small>0.160 to 0.525</small> | 11.3 |
| LVT_PCH_4C5F0 | 3.2/0.94 | 2.33<br><small>1.20 to 4.24</small> | 554<br><small>182 to 859</small> | 412<br><small>44 to 703</small> | 151<br><small>147 to 162</small> | 38<br><small>38 to 38</small> | 0.323<br><small>0.172 to 0.548</small> | 10.8 |
| LVT_PCH_5C5F0 | 3.84/0.94 | 2.91<br><small>1.51 to 5.24</small> | 564<br><small>201 to 863</small> | 421<br><small>59 to 708</small> | 152<br><small>148 to 163</small> | 38<br><small>38 to 38</small> | 0.336<br><small>0.181 to 0.562</small> | 8.2 |
| LVT_PCH_6C5F0 | 4.48/0.94 | 3.50<br><small>1.82 to 6.23</small> | 571<br><small>214 to 866</small> | 427<br><small>70 to 711</small> | 153<br><small>148 to 164</small> | 38<br><small>38 to 39</small> | 0.344<br><small>0.188 to 0.572</small> | 7.5 |
| LVT_PCH_7C5F0 | 5.12/0.94 | 4.08<br><small>2.14 to 7.23</small> | 576<br><small>224 to 868</small> | 432<br><small>78 to 713</small> | 153<br><small>149 to 164</small> | 39<br><small>38 to 39</small> | 0.351<br><small>0.193 to 0.579</small> | 6.6 |
| LVT_PCH_8C5F0 | 5.76/0.94 | 4.66<br><small>2.46 to 8.23</small> | 581<br><small>232 to 870</small> | 435<br><small>84 to 715</small> | 154<br><small>149 to 164</small> | 39<br><small>39 to 39</small> | 0.356<br><small>0.196 to 0.584</small> | 7.2 |
| LVT_PCH_9C5F0 | 6.4/0.94 | 5.15<br><small>2.69 to 9.22</small> | 582<br><small>233 to 871</small> | 438<br><small>87 to 716</small> | 152<br><small>149 to 162</small> | 38<br><small>38 to 39</small> | 0.355<br><small>0.195 to 0.586</small> | 7.6 |
| LVT_PCH_10C5F0 | 7.04/0.94 | 5.59<br><small>2.87 to 10.2</small> | 582<br><small>230 to 873</small> | 439<br><small>89 to 717</small> | 151<br><small>148 to 159</small> | 38<br><small>38 to 38</small> | 0.351<br><small>0.192 to 0.587</small> | 7.1 |
| LVT_PCH_11C5F0 | 7.68/0.94 | 6.06<br><small>3.06 to 11.3</small> | 582<br><small>227 to 875</small> | 440<br><small>91 to 718</small> | 149<br><small>148 to 157</small> | 37<br><small>37 to 38</small> | 0.348<br><small>0.189 to 0.588</small> | 6.2 |

## $g_m/I_D$ = 15

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| LVT_PCH_2C5F0 * | 1.92/0.94 | 0.191<br><small>0.066 to 0.543</small> | 373<br><small>217 to 731</small> | 380<br><small>287 to 687</small> | 69<br><small>69 to 84</small> | 36<br><small>35 to 36</small> | 0.102<br><small>0.035 to 0.270</small> | 9.7 |
| LVT_PCH_3C5F0 * | 2.56/0.94 | 0.272<br><small>0.078 to 0.731</small> | 390<br><small>219 to 734</small> | 398<br><small>299 to 696</small> | 70<br><small>67 to 81</small> | 36<br><small>36 to 37</small> | 0.107<br><small>0.031 to 0.269</small> | 11.2 |
| LVT_PCH_4C5F0 * | 3.2/0.94 | 0.360<br><small>0.083 to 0.924</small> | 404<br><small>217 to 737</small> | 412<br><small>309 to 703</small> | 70<br><small>65 to 80</small> | 37<br><small>36 to 37</small> | 0.112<br><small>0.026 to 0.270</small> | 10.7 |
| LVT_PCH_5C5F0 * | 3.84/0.94 | 0.448<br><small>0.086 to 1.12</small> | 414<br><small>213 to 739</small> | 421<br><small>316 to 708</small> | 71<br><small>63 to 79</small> | 37<br><small>36 to 38</small> | 0.115<br><small>0.023 to 0.271</small> | 8.2 |
| LVT_PCH_6C5F0 * | 4.48/0.94 | 0.537<br><small>0.088 to 1.32</small> | 421<br><small>208 to 741</small> | 427<br><small>321 to 711</small> | 71<br><small>62 to 79</small> | 37<br><small>36 to 38</small> | 0.118<br><small>0.020 to 0.272</small> | 7.4 |
| LVT_PCH_7C5F0 * | 5.12/0.94 | 0.625<br><small>0.090 to 1.52</small> | 426<br><small>204 to 743</small> | 432<br><small>324 to 713</small> | 72<br><small>61 to 79</small> | 37<br><small>36 to 38</small> | 0.119<br><small>0.018 to 0.272</small> | 6.6 |
| LVT_PCH_8C5F0 * | 5.76/0.94 | 0.714<br><small>0.091 to 1.72</small> | 431<br><small>200 to 744</small> | 435<br><small>327 to 715</small> | 72<br><small>60 to 79</small> | 38<br><small>36 to 38</small> | 0.121<br><small>0.016 to 0.273</small> | 7.0 |
| LVT_PCH_9C5F0 * | 6.4/0.94 | 0.790<br><small>0.129 to 1.95</small> | 432<br><small>217 to 747</small> | 438<br><small>330 to 716</small> | 71<br><small>61 to 78</small> | 37<br><small>36 to 38</small> | 0.121<br><small>0.020 to 0.278</small> | 7.5 |
| LVT_PCH_10C5F0 * | 7.04/0.94 | 0.860<br><small>0.188 to 2.22</small> | 432<br><small>66 to 750</small> | 439<br><small>142 to 717</small> | 70<br><small>63 to 78</small> | 37<br><small>36 to 37</small> | 0.121<br><small>0.027 to 0.287</small> | 7.0 |
| LVT_PCH_11C5F0 * | 7.68/0.94 | 0.933<br><small>0.247 to 2.51</small> | 433<br><small>75 to 754</small> | 440<br><small>144 to 718</small> | 69<br><small>64 to 78</small> | 36<br><small>36 to 37</small> | 0.122<br><small>0.032 to 0.296</small> | 6.1 |

\* Does not get to this $g_m/I_D$ in every corner at 125 C, and those corners are not in the range.

## $g_m/I_D$ = 20

| Cell | W/L [µm] | $I_D$ [µA] | $V_{GS}$ [mV] | $V_{TH}$ [mV] | $V_{DSAT}$ [mV] | $g_m/g_{ds}$ [dB] | $f_T$ [GHz] | $\sigma(V_{GS})$ [mV] |
|:--|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| LVT_PCH_2C5F0 * | 1.92/0.94 | 0.018<br><small>0.018 to 0.042</small> | 237<br><small>237 to 586</small> | 380<br><small>328 to 687</small> | 42<br><small>34 to 42</small> | 36<br><small>35 to 36</small> | 0.015<br><small>0.015 to 0.037</small> | 9.5 |
| LVT_PCH_3C5F0 * | 2.56/0.94 | 0.022<br><small>0.022 to 0.058</small> | 247<br><small>247 to 589</small> | 398<br><small>360 to 696</small> | 42<br><small>34 to 42</small> | 36<br><small>36 to 36</small> | 0.014<br><small>0.014 to 0.037</small> | 11.1 |
| LVT_PCH_4C5F0 * | 3.2/0.94 | 0.026<br><small>0.026 to 0.075</small> | 253<br><small>253 to 593</small> | 412<br><small>382 to 703</small> | 42<br><small>35 to 42</small> | 37<br><small>36 to 37</small> | 0.013<br><small>0.013 to 0.038</small> | 10.6 |
| LVT_PCH_5C5F0 * | 3.84/0.94 | 0.028<br><small>0.028 to 0.093</small> | 255<br><small>255 to 597</small> | 421<br><small>398 to 708</small> | 42<br><small>35 to 42</small> | 37<br><small>36 to 37</small> | 0.012<br><small>0.012 to 0.038</small> | 8.2 |
| LVT_PCH_6C5F0 * | 4.48/0.94 | 0.030<br><small>0.030 to 0.110</small> | 256<br><small>256 to 599</small> | 427<br><small>408 to 711</small> | 41<br><small>35 to 41</small> | 37<br><small>36 to 37</small> | 0.011<br><small>0.011 to 0.039</small> | 7.3 |
| LVT_PCH_7C5F0 * | 5.12/0.94 | 0.032<br><small>0.032 to 0.127</small> | 256<br><small>256 to 601</small> | 432<br><small>417 to 713</small> | 41<br><small>35 to 41</small> | 37<br><small>37 to 37</small> | 0.010<br><small>0.010 to 0.039</small> | 6.5 |
| LVT_PCH_8C5F0 * | 5.76/0.94 | 0.034<br><small>0.034 to 0.144</small> | 256<br><small>256 to 602</small> | 435<br><small>423 to 715</small> | 41<br><small>35 to 41</small> | 37<br><small>37 to 37</small> | &lt;0.01<br><small>&lt;0.01 to 0.039</small> | 6.8 |
| LVT_PCH_9C5F0 * | 6.4/0.94 | 0.044<br><small>0.044 to 0.163</small> | 266<br><small>266 to 604</small> | 438<br><small>425 to 716</small> | 41<br><small>35 to 41</small> | 37<br><small>36 to 37</small> | 0.011<br><small>0.011 to 0.040</small> | 7.4 |
| LVT_PCH_10C5F0 * | 7.04/0.94 | 0.058<br><small>0.058 to 0.182</small> | 277<br><small>277 to 607</small> | 439<br><small>425 to 717</small> | 41<br><small>35 to 41</small> | 37<br><small>36 to 37</small> | 0.013<br><small>0.013 to 0.040</small> | 6.9 |
| LVT_PCH_11C5F0 * | 7.68/0.94 | 0.072<br><small>0.072 to 0.201</small> | 285<br><small>285 to 609</small> | 440<br><small>424 to 718</small> | 41<br><small>35 to 41</small> | 37<br><small>36 to 37</small> | 0.015<br><small>0.015 to 0.041</small> | 6.1 |

\* Does not get to this $g_m/I_D$ in every corner at 125 C, and those corners are not in the range.
