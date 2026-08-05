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
#-   cd work && cicpy spi2mag <netlist> REY_ATR_SKY130A REYNORES --techlib sky130
#-   make drc CELL=REYNORES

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


    nmos.updateBoundingRect()
    pmos.updateBoundingRect()
    pmos.abutTop(nmos, space=branch_gap)
    nmos.updateBoundingRect()
    pmos.updateBoundingRect()

    layout._route_scopes = {"nmos": nmos, "pmos": pmos,
                            "n_pair": n_pair, "p_pair": p_pair}

def beforeRoute(layout):
    #- Power rings only. cicpy's M1 is magic locali, which is where these
    #- cells put every pin, so the rings go on M2 -- the first layer the
    #- cells leave empty. That much is clean.
    layout.addRouteRing("M2", "VDD_1V8", "t", widthmult=3, spacemult=2)
    layout.addRouteRing("M2", "VSS", "b", widthmult=3, spacemult=2)

    layout.addPowerStrap("VDD_1V8", "", "top", align="right")
    layout.addPowerStrap("VSS", "", "bottom", align="right")

    #- addPowerConnection is not used, it shorts a whole row here. It
    #- copies the pin's own rectangle and stretches it to the ring on the
    #- pin's layer, with the via up at the ring, so a VSS strap from the
    #- upper device's source runs down through the lower device's drain and
    #- gate. Same mechanism that shorted the VCP ladder in LELOTEMP_OTA,
    #- different layer. Its geometry cannot be changed, every JNWATR design
    #- depends on it, so addPowerStrap above is the corrected version:
    #- strap on the ring's layer, via at the pin, one routing width rather
    #- than the full width of the pin, and aligned to the far edge of its
    #- own pin. All four matter. The pmos source pin is 1080 units wide and
    #- overlaps the drain in x, so a centred strap clears every net but
    #- still lands 0.13 um from the drain's via pad on the same layer,
    #- which is met1.2. align="right" buys that clearance.
    #-
    #- Signals then route. VBN has pins in both rows and in every column,
    #- the shape that could not be routed at all on the JNWATR cells, where
    #- M2 is full of the cells' own rails so a trunk crossing a column
    #- lands on another net's access pads. That is LELOTEMP_OTA's VD3.
    #-
    #- Two nets whose pins share rows need their trunks sent in opposite
    #- directions, "left" against the default right. With both trunks on
    #- the same side the outer net's horizontal bar has to cross the inner
    #- net's trunk and lands on its via pad, both being on the horizontal
    #- layer, and no choice of track or cuts avoids it.
    layout.addOrthogonalConnectivityRoute("M4", "M3", "^VBN$", "onTopLeft,track2", 1, "", "")
    layout.addOrthogonalConnectivityRoute("M4", "M3", "^VO$", "left,track1", 1, "", "")

    #- 2 DRC errors remain, met2.2 spacing and met2.7 hole area, both
    #- between the two nets' horizontal bars. They are a cell property, not
    #- a router one: REYATR puts the D pin at y 360..440 and the G pin at
    #- 440..520, touching, so two nets landing on a drain and the gate above
    #- it have nowhere to put their bars. Giving G some clearance from D in
    #- cic/ip.py is the fix, and it changes every cell in the library.
