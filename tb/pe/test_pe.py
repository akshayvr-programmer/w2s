import sys
from pathlib import Path

import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "model"))
from golden import matmul_int8


async def setup(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value = 1
    dut.clear.value = 0
    dut.en.value = 0
    dut.a_in.value = 0
    dut.b_in.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst.value = 0


@cocotb.test()
async def reset_empties_trays(dut):
    await setup(dut)
    assert dut.a_out.value.to_signed() == 0
    assert dut.b_out.value.to_signed() == 0
    assert dut.acc.value.to_signed() == 0


@cocotb.test()
async def trays_pass_one_cycle_later(dut):
    await setup(dut)
    rng = np.random.default_rng(7)
    for _ in range(200):
        a = int(rng.integers(-128, 128))
        b = int(rng.integers(-128, 128))
        dut.a_in.value = a
        dut.b_in.value = b
        dut.en.value = 1
        await FallingEdge(dut.clk)
        assert dut.a_out.value.to_signed() == a, "a_out should be last cycle's a_in"
        assert dut.b_out.value.to_signed() == b, "b_out should be last cycle's b_in"


@cocotb.test()
async def en_low_freezes_everything(dut):
    await setup(dut)
    dut.a_in.value = 9
    dut.b_in.value = -7
    dut.en.value = 1
    await FallingEdge(dut.clk)
    dut.en.value = 0
    dut.a_in.value = 100
    dut.b_in.value = 100
    for _ in range(5):
        await FallingEdge(dut.clk)
        assert dut.a_out.value.to_signed() == 9, "a_out moved while en was low"
        assert dut.b_out.value.to_signed() == -7, "b_out moved while en was low"
        assert dut.acc.value.to_signed() == -63, "acc changed while en was low"


@cocotb.test()
async def accumulates_like_golden(dut):
    await setup(dut)
    rng = np.random.default_rng(99)
    for trial in range(100):
        k = int(rng.integers(1, 33))
        a_vec = rng.integers(-128, 128, size=k, dtype=np.int8)
        b_vec = rng.integers(-128, 128, size=k, dtype=np.int8)
        dut.clear.value = 1
        await FallingEdge(dut.clk)
        dut.clear.value = 0
        for x, y in zip(a_vec, b_vec):
            dut.a_in.value = int(x)
            dut.b_in.value = int(y)
            dut.en.value = 1
            await FallingEdge(dut.clk)
        dut.en.value = 0
        exp = int(matmul_int8(a_vec.reshape(1, -1), b_vec.reshape(-1, 1))[0, 0])
        got = dut.acc.value.to_signed()
        assert got == exp, f"trial {trial}: got {got}, expected {exp}"
        