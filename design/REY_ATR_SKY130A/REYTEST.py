#- Smoke test for autolayout against REY_ATR_SKY130A.
#-
#- Two stacks, one per device type, each tapped and abutted into a row.
#- It exists to answer the question the library has to pass before any
#- real cell is retargeted onto it: does cicpy find the tap cells, and is
#- the result DRC clean. addTaps() derives the tap name from the device
#- by replacing the trailing C<n>F<n>, so REYATR_NCH_8C5F0 asks for
#- REYATR_NCH_8CTAPBOT, which is why cic/ip.py emits one tap pair per
#- contact count rather than one shared pair per device type.
#-
#-   cd work && cicpy spi2mag <netlist> REY_ATR_SKY130A REYTEST --techlib sky130
#-   make drc CELL=REYTEST

data = {
    "afterPaint": [
        {"resetOrigins": [[1]]},
    ]
}


def beforePlace(layout):
    layout.noPowerRoute = True
    layout.place_xspace = [0]
    layout.place_yspace = [0]


def afterPlace(layout):
    branch_gap = 2 * layout.um

    nmos = layout.makeCellGroup("nmos")
    n_pair = nmos.addStackByGroup("xn", name="n_pair")
    n_pair.stack()
    n_pair.addTaps()

    #- the LVT pmos has no tap of its own, addTaps falls back to the plain
    #- tap of the same width class, which is the case worth covering here
    pmos = layout.makeCellGroup("pmos")
    p_pair = pmos.addStackByGroup("xp", name="p_pair")
    p_pair.stack()
    p_pair.addTaps()

    #- the resistor brings its own guard ring, it is not tapped by cicpy
    res = layout.makeCellGroup("res")
    r_deg = res.addStackByGroup("xr", name="r_deg")
    r_deg.stack()

    nmos.updateBoundingRect()
    pmos.updateBoundingRect()
    res.updateBoundingRect()
    pmos.abutTop(nmos, space=branch_gap)
    nmos.updateBoundingRect()
    pmos.updateBoundingRect()
    r_deg.abutRight(pmos, space=branch_gap)
    res.updateBoundingRect()

    layout._route_scopes = {"nmos": nmos, "pmos": pmos, "res": res,
                            "n_pair": n_pair, "p_pair": p_pair, "r_deg": r_deg}

def beforeRoute(layout):
    #- Power rings only. cicpy's M1 is magic locali, which is where these
    #- cells put every pin, so the rings go on M2 -- the first layer the
    #- cells leave empty. That much is clean.
    layout.addRouteRing("M2", "VDD_1V8", "t", widthmult=3, spacemult=2)
    layout.addRouteRing("M2", "VSS", "b", widthmult=3, spacemult=2)

    layout.addPowerStrap("VDD_1V8", "", "top", align="right")
    layout.addPowerStrap("VSS", "", "bottom", align="right")

    #- addPowerConnection is NOT called, it shorts a whole row here, and
    #- the reason is a cicpy limit rather than anything about these cells.
    #- It copies the pin's own rectangle and stretches it to the ring, on
    #- the pin's own layer, with the via at the ring instead of at the pin.
    #- So a VSS strap from the source of the upper device runs down through
    #- the drain and gate of the lower one, in locali, and shorts them.
    #- This is the same mechanism that shorted the VCP ladder in
    #- LELOTEMP_OTA, where the layer happened to be M2 instead.
    #-
    #- Strapping on the ring's layer with the via down at the pin was tried
    #- and is not sufficient on its own: the pmos source pin is 1080 units
    #- wide and overlaps the drain pin in x, so even a correct strap covers
    #- the column where a signal needs its own via stack. It also changes
    #- every existing JNWATR design, since there the pins are on M2 and the
    #- ring on M1, so the same code path fires: LELOTEMP_CMP went from 0
    #- shorts and 0 DRC to 1 short and 71 DRC errors. A fix has to strap on
    #- the ring's layer, place the via at the pin, keep the strap narrow
    #- rather than pin-wide, and stay off the pins it is not connecting.
    #-
    #- Signals are not routed for the same reason: they need the power
    #- straps in place first. What was measured, with the straps removed,
    #- is that VBN routes with 0 shorts on M4/M3 -- pins in both rows and
    #- every column, the exact shape that could not be routed at all on the
    #- JNWATR cells, where M2 is full of the cells' own rails. See
    #- LELOTEMP_OTA's VD3. That is the result this library was built for.
    #-
    #- Beyond that, two nets whose pins share rows still cannot both reach
    #- a trunk: the outer net's horizontal bar crosses the inner net's
    #- trunk and lands on its via pad, both being on the horizontal layer.
    #- Opposite trunk directions do not help. Same gap the layout guide
    #- records as "one net per row channel".
