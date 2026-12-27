# Every transistor in the library, swept over the gate voltage.
#
#   make all     simulate typical, corners and mismatch, and write the pages
#   make pages   only write the pages, from the simulations in output_dc
#
# The pages are documents/transistors*.md and media/mos_*.svg. The docs
# workflow puts them on analogicus.com/rey_atr_sky130a.

THREADS=6
PYTHON=python3

all: typical etc mc pages

mos.spi: gen.py $(wildcard ../../design/REY_ATR_SKY130A/REYATR_*CH_*.sch)
	${PYTHON} gen.py

typical: mos.spi
	cicsim run --name Sch_typical dc Sch Gt Ktt Tt Vt

etc: mos.spi
	cicsim run --threads ${THREADS} --name Sch_etc dc Sch Gt "Kss,Kff,Ksf,Kfs" "Tl,Th" Vt

mc: mos.spi
	cicsim run --threads ${THREADS} --count 50 --name Sch_mc dc Sch Gt Kttmm Tt Vt

pages:
	${PYTHON} pages.py

clean:
	-rm -rf output_* __pycache__ *.run
