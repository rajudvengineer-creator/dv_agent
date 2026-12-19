import random
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

DEPTH = 16


class Model:
    def __init__(self):
        self.q = []
        self.dout = 0

    def step(self, wr, rd, din):
        was_full = len(self.q) == DEPTH
        was_empty = len(self.q) == 0
        if wr and not was_full:
            self.q.append(din)
        if rd and not was_empty:
            self.dout = self.q.pop(0)


async def reset(dut):
    dut.rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    dut.din.value = 0
    await ClockCycles(dut.clk, 3)
    dut.rst_n.value = 1
    await FallingEdge(dut.clk)


async def setup(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)
    return Model()


async def step(dut, m, wr=0, rd=0, din=0):
    dut.wr_en.value = wr
    dut.rd_en.value = rd
    dut.din.value = din
    await FallingEdge(dut.clk)
    m.step(wr, rd, din)
    assert int(dut.full.value) == int(len(m.q) == DEPTH), "full flag mismatch"
    assert int(dut.empty.value) == int(len(m.q) == 0), "empty flag mismatch"
    got = int(dut.dout.value)
    assert got == m.dout, f"dout {got} != expected {m.dout}"


@cocotb.test()
async def test_reset(dut):
    m = await setup(dut)
    await step(dut, m)
    assert int(dut.empty.value) == 1
    assert int(dut.full.value) == 0


@cocotb.test()
async def test_fill_and_drain(dut):
    m = await setup(dut)
    for i in range(DEPTH):
        await step(dut, m, wr=1, din=i + 1)
    assert int(dut.full.value) == 1
    await step(dut, m, wr=1, din=0xAA)
    for _ in range(DEPTH):
        await step(dut, m, rd=1)
    assert int(dut.empty.value) == 1
    await step(dut, m, rd=1)


@cocotb.test()
async def test_random(dut):
    m = await setup(dut)
    random.seed(1)
    for p_wr, p_rd in [(0.8, 0.2), (0.2, 0.8), (0.5, 0.5)]:
        for _ in range(500):
            await step(
                dut, m,
                wr=int(random.random() < p_wr),
                rd=int(random.random() < p_rd),
                din=random.randint(0, 255),
            )
