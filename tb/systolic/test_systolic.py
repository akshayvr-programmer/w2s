import sys
from pathlib import Path

import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "model"))
from golden import matmul_int8


def pack(values, width):
    word = 0
    for idx, v in enumerate(values):
        word |= (int(v) & ((1 << width) - 1)) << (idx * width)
    return word


def unpack_signed(word, count, width):
    out = []
    for idx in range(count):
        raw = (word >> (idx * width)) & ((1 << width) - 1)
        if raw >= 1 << (width - 1):
            raw -= 1 << width
        out.append(raw)
    return out


def skewed_inputs(A, B):
    N, K = A.shape
    cycles = K + 2 * (N - 1) + 1
    a_steps, b_steps = [], []
    for t in range(cycles):
        a_col = []
        b_row = []
        for r in range(N):
            k = t - r
            a_col.append(A[r, k] if 0 <= k < K else 0)
            b_row.append(B[k, r] if 0 <= k < K else 0)
        a_steps.append(a_col)
        b_steps.append(b_row)
    return a_steps, b_steps


async def setup(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value = 1
    dut.clear.value = 0
    dut.en.value = 0
    dut.a_left.value = 0
    dut.b_top.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst.value = 0


async def run_matmul(dut, A, B):
    N = int(dut.N.value)
    dut.clear.value = 1
    await FallingEdge(dut.clk)
    dut.clear.value = 0
    a_steps, b_steps = skewed_inputs(A, B)
    dut.en.value = 1
    for a_col, b_row in zip(a_steps, b_steps):
        dut.a_left.value = pack(a_col, 8)
        dut.b_top.value = pack(b_row, 8)
        await FallingEdge(dut.clk)
    dut.en.value = 0
    flat = unpack_signed(int(dut.c_flat.value), N * N, 32)
    return np.array(flat, dtype=np.int64).reshape(N, N)


@cocotb.test()
async def identity(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(3)
    A = rng.integers(-128, 128, size=(N, N), dtype=np.int8)
    I = np.eye(N, dtype=np.int8)
    got = await run_matmul(dut, A, I)
    assert np.array_equal(got, A.astype(np.int64)), f"A x I should be A\n{got}"


@cocotb.test()
async def all_minus_128(dut):
    await setup(dut)
    N = int(dut.N.value)
    A = np.full((N, 64), -128, dtype=np.int8)
    B = np.full((64, N), -128, dtype=np.int8)
    got = await run_matmul(dut, A, B)
    assert np.array_equal(got, matmul_int8(A, B)), f"extreme case wrong\n{got}"


@cocotb.test()
async def random_matrices(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(2026)
    for trial in range(100):
        K = int(rng.integers(1, 33))
        A = rng.integers(-128, 128, size=(N, K), dtype=np.int8)
        B = rng.integers(-128, 128, size=(K, N), dtype=np.int8)
        got = await run_matmul(dut, A, B)
        exp = matmul_int8(A, B)
        assert np.array_equal(got, exp), f"trial {trial}, K={K}\ngot\n{got}\nexpected\n{exp}"
        