# w2s: Weights to Silicon

![tests](https://github.com/akshayvr-programmer/w2s/actions/workflows/test.yml/badge.svg)

An open stack for running small LLMs on edge silicon: a RISC-V core, a transformer accelerator, and a compiler that loads Hugging Face models with one command.

## Status

- [x] Golden model (Python, bit-exact int8 matmul and requantization)
- [x] MAC unit (Verilog), verified with cocotb against the golden model
- [x] C matmul and requantization, verified against the golden model
- [x] One-command regression: `make test`
- [ ] Systolic array
- [ ] Inference engine

## Run the tests

    make test

    