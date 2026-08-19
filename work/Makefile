
#- Core makefile provides the following commands:
# -----------------------------------------------------------
# gds: generate gds/<CELL>.gds
# cdl: generate cdl/<CELL>.cdl
# xsch: generate xsch/<CELL>.spice
# lvs: Check cdl/<CELL>.cdl versus ../design/<LIB>/<CELL>.mag
# lpe: Extract parasitics lpe/<CELL>.spi
# drc: Run design rule checks on ../design/<LIB>/<CELL>.mag
# -----------------------------------------------------------

PREFIX=
LIB=REY_ATR_SKY130A
#- REYATR_TOP is a placement collage without bulk hookup, so it cannot
#- pass LVS standalone; default to a complete, LVS-clean cell.
CELL=REYATR_HRPPO12

#- Provide cells you want to check for the lvsall drcall commands
CELLS = REYATR_HRPPO2 REYATR_HRPPO8 REYATR_HRPPO12

include ../tech/make/core.make
