# Shared standalone flow for the autonomous clock and rail supervisor.
PYTHON ?= python3
BGR ?= ../ics55_bgr
PHYS_PYTHON ?= $(COMMUNITY)/.venv/bin/python
XSCHEM ?= xschem
NGSPICE ?= ngspice
YOSYS ?= yosys
JOBS ?= 8
export TOP POWER MODEL NGSPICE COMMUNITY XSCHEM XSCHEM_SHAREDIR XSCHEMRC JOBS
export PYTHONPATH := $(CURDIR):$(abspath $(ANALOGLIB)):$(abspath $(BGR)):$(COMMUNITY)/tech/klayout/python:$(PYTHONPATH)
.PHONY: test generate schematic layout pv pex pvt post verify

test:
	$(PYTHON) -m boot_release test
	$(PYTHON) -m unittest discover -s tests -v
	$(YOSYS) -q -p 'read_verilog -lib views/$(TOP).v; hierarchy -check -top $(TOP)'

generate:
	$(PYTHON) reference.py
schematic: generate
	$(PYTHON) -c 'from reference import design; from schematic import check; check([design().cell()],".")'
layout:
	$(PHYS_PYTHON) layout.py
	$(PHYS_PYTHON) interface.py
	$(YOSYS) -q -p 'read_liberty -lib build/physical/$(TOP).lib'
pv: layout
	bash $(ANALOGLIB)/pv.sh
pex: pv
	$(PHYS_PYTHON) -m pex
	$(PHYS_PYTHON) -m connectivity
	$(PHYS_PYTHON) -m reduce
pvt:
	$(PYTHON) $(SCREEN) pvt
post: pex
	$(PYTHON) $(SCREEN) post
verify: test schematic pvt post $(EXTRA_VERIFY)
	$(PYTHON) -m boot_release package
