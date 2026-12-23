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
    dut.a.value = 0
    dut.b.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst.value = 0


async def run_dot(dut, a_vec, b_vec):
    dut.clear.value = 1
    await FallingEdge(dut.clk)
    dut.clear.value = 0
    for x, y in zip(a_vec, b_vec):
        dut.a.value = int(x)
        dut.b.value = int(y)
        dut.en.value = 1
        await FallingEdge(dut.clk)
    dut.en.value = 0
    return dut.acc.value.to_signed()


def expected(a_vec, b_vec):
    A = np.array(a_vec, dtype=np.int8).reshape(1, -1)
    B = np.array(b_vec, dtype=np.int8).reshape(-1, 1)
    return int(matmul_int8(A, B)[0, 0])


@cocotb.test()
async def hand_checked(dut):
    await setup(dut)
    got = await run_dot(dut, [1, -2, 3, 4], [5, 6, -7, 8])
    assert got == 4, f"got {got}, expected 4"


@cocotb.test()
async def extremes(dut):
    await setup(dut)
    cases = [
        ([-128], [-128]),
        ([-128], [127]),
        ([127], [127]),
        ([0, 0, 0], [0, 0, 0]),
        ([-128] * 64, [-128] * 64),
    ]
    for a_vec, b_vec in cases:
        got = await run_dot(dut, a_vec, b_vec)
        exp = expected(a_vec, b_vec)
        assert got == exp, f"{a_vec[:3]}... got {got}, expected {exp}"


@cocotb.test()
async def clear_beats_enable(dut):
    await setup(dut)
    await run_dot(dut, [10], [10])
    dut.clear.value = 1
    dut.en.value = 1
    dut.a.value = 5
    dut.b.value = 5
    await FallingEdge(dut.clk)
    got = dut.acc.value.to_signed()
    assert got == 0, f"clear should win over en, got {got}"


@cocotb.test()
async def random_dot_products(dut):
    await setup(dut)
    rng = np.random.default_rng(1234)
    for trial in range(500):
        k = int(rng.integers(1, 65))
        a_vec = rng.integers(-128, 128, size=k)
        b_vec = rng.integers(-128, 128, size=k)
        got = await run_dot(dut, a_vec, b_vec)
        exp = expected(a_vec, b_vec)
        assert got == exp, f"trial {trial}, k={k}: got {got}, expected {exp}"

        