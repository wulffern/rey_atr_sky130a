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
    layout.addRouteRing("M1", "VDD_1V8", "t", widthmult=3, spacemult=2)
    layout.addRouteRing("M1", "VSS", "b", widthmult=3, spacemult=2)

    layout.addPowerGuardConnection("VDD_1V8")
    layout.addPowerGuardConnection("VSS")
    #- one link per guard column out to the ring, taken from the body pin
    #- so the strap runs up inside the guard and crosses nothing
    layout.addPowerStrap("VDD_1V8", "", "top", terminals=("B",))
    layout.addPowerStrap("VSS", "", "bottom", terminals=("B",))

    #- The power connection is local and there is no strap. Every device
    #- here is ringed by its own tap, the source pin sits 0.96 um from the
    #- guard column beside it on the same layer, and the guard is already
    #- continuous through the stack and tied side to side by the tap cells.
    #- So the supply reaches the device at the device's own row and nothing
    #- runs the height of the column: M2 upward stays completely empty.
    #-
    #- Neither of the other two is right for these cells.
    #- addPowerConnection stretches the pin's own rectangle to the ring on
    #- the pin's layer, which drags locali across every pin below it and
    #- shorts a whole row; that is the same mechanism that shorted the VCP
    #- ladder in LELOTEMP_OTA. addPowerStrap fixes the layer and the via but
    #- still carries a rail up the column, and in LELOTEMP_OTAR that rail
    #- lands on the drain of its own device, because REYATR's S and D pins
    #- overlap in x. Neither problem exists if the supply never travels.
    #-
    #- The 2 opens left are the guard network against the ring, one link
    #- per guard column rather than one per device. Not written yet.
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
    layout.addOrthogonalConnectivityRoute("M4", "M3", "^VBN$", "onTopLeft,track2,branchtrack0", 1, "", "")
    layout.addOrthogonalConnectivityRoute("M4", "M3", "^VO$", "left,track1", 1, "", "")

    #- branchtrack0 on VBN is not decoration. VBN is diode connected, so it
    #- lands on a drain and on the gate directly above it, and REYATR puts
    #- those pins at y 360..440 and 440..520, touching. Routed one branch
    #- per pin that gives two bars 20 units apart: met2.2 spacing, and the
    #- 0.079 um2 gap enclosed between them is met2.7 hole area. Two errors
    #- from one net, not from two nets colliding. branchtrack collapses the
    #- branches of a net into a single band, which merges the two bars into
    #- one and removes both. Worth knowing before anyone reaches for the
    #- pin geometry: no cell has to change for this.
    #-
    #- 1 DRC error is left, met3.1, metal3 width under 0.3 um. Located:
    #- magic puts it at a 26 unit ledge of bare trunk. A cut's pads sit
    #- centred on the cut instance's origin, but
    #- Route._instantiate_cut_on_rect_x places that origin on the trunk's
    #- x1, so a pad wider than the trunk hangs off one side. Here the trunk
    #- is 60 units and its pad 68, landing at x 1690..1758 against a trunk
    #- at 1724..1784, and the 1758..1784 remainder is 0.13 um of trunk with
    #- no pad over it.
    #-
    #- Not fixed, because the obvious repairs make it worse rather than
    #- better and it wants someone with the cut geometry in their head.
    #- Centring the pad on the trunk trades met3.1 for a via2.1a width
    #- error, the cut lands off grid. Aligning the pad's left edge to the
    #- trunk's left edge gives two errors as well. The likely real fix is
    #- for the trunk to take the width of the pad that will land on it,
    #- rather than the layer's minimum width, so there is never a ledge.
