SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(shell pwd)/rtl/fifo.v
COCOTB_TOPLEVEL = fifo
COCOTB_TEST_MODULES = test_fifo
export PYTHONPATH := $(shell pwd)/tests:$(PYTHONPATH)
include $(shell cocotb-config --makefiles)/Makefile.sim
