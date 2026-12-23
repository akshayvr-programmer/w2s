import sys
from pathlib import Path

import numpy as np
from golden import linear_int8

SHIFT = 24


def main(out_path, n_cases=300, seed=1):
    rng = np.random.default_rng(seed)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        np.array([n_cases], dtype="<i4").tofile(f)
        for _ in range(n_cases):
            M, K, N = (int(v) for v in rng.integers(1, 33, size=3))
            x = rng.integers(-128, 128, size=(M, K), dtype=np.int8)
            W = rng.integers(-128, 128, size=(K, N), dtype=np.int8)
            bias = rng.integers(-20000, 20001, size=N).astype(np.int32)
            scale = rng.uniform(1 / 3000, 1 / 300)
            multiplier = int(round(scale * (1 << SHIFT)))
            y = linear_int8(x, W, bias, multiplier, SHIFT)
            np.array([M, K, N, multiplier, SHIFT], dtype="<i4").tofile(f)
            x.tofile(f)
            W.tofile(f)
            bias.astype("<i4").tofile(f)
            y.tofile(f)
    print(f"wrote {n_cases} linear cases to {out_path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "build/linear_vectors.bin")
    