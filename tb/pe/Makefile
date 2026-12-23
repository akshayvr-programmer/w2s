SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(abspath ../../rtl/mac.v) $(abspath ../../rtl/pe.v)
COCOTB_TOPLEVEL = pe
COCOTB_TEST_MODULES = test_pe
include $(shell cocotb-config --makefiles)/Makefile.sim
