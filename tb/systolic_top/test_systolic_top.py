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


async def setup(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value = 1
    dut.clear.value = 0
    dut.en.value = 0
    dut.a_cols.value = 0
    dut.b_rows.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst.value = 0


async def run_matmul(dut, A, B):
    N, K = A.shape
    dut.clear.value = 1
    await FallingEdge(dut.clk)
    dut.clear.value = 0
    dut.en.value = 1
    for t in range(K + 2 * (N - 1) + 1):
        if t < K:
            dut.a_cols.value = pack(A[:, t], 8)
            dut.b_rows.value = pack(B[t, :], 8)
        else:
            dut.a_cols.value = 0
            dut.b_rows.value = 0
        await FallingEdge(dut.clk)
    dut.en.value = 0
    flat = unpack_signed(int(dut.c_flat.value), N * N, 32)
    return np.array(flat, dtype=np.int64).reshape(N, N)


@cocotb.test()
async def random_matrices_plain_feed(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(77)
    for trial in range(100):
        K = int(rng.integers(1, 33))
        A = rng.integers(-128, 128, size=(N, K), dtype=np.int8)
        B = rng.integers(-128, 128, size=(K, N), dtype=np.int8)
        got = await run_matmul(dut, A, B)
        exp = matmul_int8(A, B)
        assert np.array_equal(got, exp), f"trial {trial}, K={K}\ngot\n{got}\nexpected\n{exp}"


@cocotb.test()
async def back_to_back_matmuls(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(8)
    for trial in range(20):
        A = rng.integers(-128, 128, size=(N, N), dtype=np.int8)
        B = rng.integers(-128, 128, size=(N, N), dtype=np.int8)
        got = await run_matmul(dut, A, B)
        assert np.array_equal(got, matmul_int8(A, B)), f"back-to-back trial {trial} wrong"
        