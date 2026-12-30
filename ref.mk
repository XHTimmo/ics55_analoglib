# Shared public and local targets for OD33 reference IPs.
PYTHON ?= python3
PHYS_PYTHON ?= $(COMMUNITY)/.venv/bin/python
BGR ?= ../ics55_ecos_bgr
NGSPICE ?= ngspice
XSCHEM ?= xschem
YOSYS ?= yosys
JOBS ?= 8
export PYTHONPATH := $(CURDIR):$(abspath $(ANALOGLIB)):$(abspath $(BGR)):$(COMMUNITY)/tech/klayout/python:$(PYTHONPATH)
export TOP MODEL COMMUNITY NGSPICE XSCHEM XSCHEM_SHAREDIR XSCHEMRC JOBS
.PHONY: test generate schematic layout pv pex pvt ac tran mc post verify

test:
	$(PYTHON) $(ANALOGLIB)/ref_test.py
	$(YOSYS) -q -p 'read_verilog -lib views/$(TOP).v; hierarchy -check -top $(TOP)'

generate:
	$(PYTHON) reference.py

schematic: generate
	$(PYTHON) -c 'from schematic import check; from reference import design; check([design().cell()],".")'

layout:
	$(PHYS_PYTHON) $(ANALOGLIB)/ref_layout.py
	$(PHYS_PYTHON) $(ANALOGLIB)/ref_interface.py
	$(YOSYS) -q -p 'read_liberty -lib build/physical/$(TOP).lib'

pv: layout
	bash $(ANALOGLIB)/pv.sh

pex: pv
	$(PHYS_PYTHON) $(ANALOGLIB)/pex.py
	$(PHYS_PYTHON) $(ANALOGLIB)/connectivity.py
	$(PHYS_PYTHON) $(ANALOGLIB)/reduce.py

pvt mc:
	$(PYTHON) $(ANALOGLIB)/refcheck.py $@
ac tran: pvt
	$(PYTHON) $(ANALOGLIB)/refcheck.py $@
post: pex pvt
	$(PYTHON) $(ANALOGLIB)/refcheck.py post

verify: test schematic ac tran mc post
	$(PYTHON) $(ANALOGLIB)/ref_package.py
