PYTHON ?= python3
NGSPICE ?= ngspice
XSCHEM ?= xschem
-include local.mk
export XSCHEM XSCHEMRC XSCHEM_SHAREDIR

.PHONY: test generate schematic characterize verify

test:
	$(PYTHON) -m unittest discover -s tests -v

generate:
	$(PYTHON) analoglib.py --out views

schematic:
	@test -f "$(XSCHEMRC)" || { echo 'Set XSCHEMRC in local.mk'; exit 1; }
	$(PYTHON) schematic.py

characterize:
	@test -f "$(MODEL)" || { echo 'Set MODEL in local.mk'; exit 1; }
	$(PYTHON) characterize.py --ngspice "$(NGSPICE)" --model "$(MODEL)"

verify: test schematic characterize

PHYS_PYTHON ?= $(COMMUNITY)/.venv/bin/python
.PHONY: layout pv
layout:
	PYTHONPATH="$(COMMUNITY)/tech/klayout/python:$(PYTHONPATH)" $(PHYS_PYTHON) fixture.py

pv: layout
	TOP=al55_coupon COMMUNITY="$(COMMUNITY)" bash pv.sh
