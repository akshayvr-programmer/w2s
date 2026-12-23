import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge


def pack(values):
    word = 0
    for idx, v in enumerate(values):
        word |= (int(v) & 0xFF) << (idx * 8)
    return word


def unpack(word, count):
    return [(word >> (idx * 8)) & 0xFF for idx in range(count)]


async def setup(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value = 1
    dut.en.value = 0
    dut.in_flat.value = 0
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst.value = 0


@cocotb.test()
async def lane_r_is_delayed_r_ticks(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(5)
    history = []
    for t in range(200):
        values = [int(v) for v in rng.integers(0, 256, size=N)]
        dut.in_flat.value = pack(values)
        dut.en.value = 1
        history.append(values)
        await FallingEdge(dut.clk)
        out = unpack(int(dut.out_flat.value), N)
        for r in range(1, N):
            exp = history[t - r + 1][r] if t - r + 1 >= 0 else 0
            assert out[r] == exp, f"tick {t}, lane {r}: got {out[r]}, expected {exp}"


@cocotb.test()
async def lane_0_is_a_plain_wire(dut):
    await setup(dut)
    dut.in_flat.value = pack([42] + [0] * (int(dut.N.value) - 1))
    await FallingEdge(dut.clk)
    assert unpack(int(dut.out_flat.value), int(dut.N.value))[0] == 42


@cocotb.test()
async def en_low_freezes_the_chains(dut):
    await setup(dut)
    N = int(dut.N.value)
    dut.en.value = 1
    for t in range(N):
        dut.in_flat.value = pack([t + 1] * N)
        await FallingEdge(dut.clk)
    frozen = unpack(int(dut.out_flat.value), N)
    dut.en.value = 0
    dut.in_flat.value = pack([99] * N)
    for _ in range(5):
        await FallingEdge(dut.clk)
        now = unpack(int(dut.out_flat.value), N)
        assert now[1:] == frozen[1:], f"chains moved while en was low: {now} vs {frozen}"
        