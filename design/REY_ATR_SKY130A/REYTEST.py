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
    r_deg.abutRight(p_pair, space=branch_gap)
    res.updateBoundingRect()

    layout._route_scopes = {"nmos": nmos, "pmos": pmos, "res": res,
                            "n_pair": n_pair, "p_pair": p_pair, "r_deg": r_deg}
