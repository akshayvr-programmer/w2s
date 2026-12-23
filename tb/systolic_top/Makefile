SIM ?= icarus
TOPLEVEL_LANG = verilog
N ?= 4
VERILOG_SOURCES = $(abspath ../../rtl/mac.v) $(abspath ../../rtl/pe.v) \
                  $(abspath ../../rtl/systolic_array.v) $(abspath ../../rtl/skew_buffer.v) \
                  $(abspath ../../rtl/systolic_top.v)
COCOTB_TOPLEVEL = systolic_top
COCOTB_TEST_MODULES = test_systolic_top
COMPILE_ARGS += -Psystolic_top.N=$(N)
include $(shell cocotb-config --makefiles)/Makefile.sim
