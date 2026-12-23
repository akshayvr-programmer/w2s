SIM ?= icarus
TOPLEVEL_LANG = verilog
N ?= 4
VERILOG_SOURCES = $(abspath ../../rtl/skew_buffer.v)
COCOTB_TOPLEVEL = skew_buffer
COCOTB_TEST_MODULES = test_skew
COMPILE_ARGS += -Pskew_buffer.N=$(N)
include $(shell cocotb-config --makefiles)/Makefile.sim
