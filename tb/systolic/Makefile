SIM ?= icarus
TOPLEVEL_LANG = verilog
N ?= 4
VERILOG_SOURCES = $(abspath ../../rtl/mac.v) $(abspath ../../rtl/pe.v) $(abspath ../../rtl/systolic_array.v)
COCOTB_TOPLEVEL = systolic_array
COCOTB_TEST_MODULES = test_systolic
COMPILE_ARGS += -Psystolic_array.N=$(N)
include $(shell cocotb-config --makefiles)/Makefile.sim
