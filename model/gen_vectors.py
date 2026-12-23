import sys
from pathlib import Path

import numpy as np
from golden import matmul_int8


def write_case(f, A, B):
    C = matmul_int8(A, B)
    M, K = A.shape
    N = B.shape[1]
    np.array([M, K, N], dtype="<i4").tofile(f)
    A.tofile(f)
    B.tofile(f)
    C.astype("<i4").tofile(f)


def random_int8(rng, shape):
    return rng.integers(-128, 128, size=shape, dtype=np.int8)


def main(out_path, n_random=500, seed=0):
    rng = np.random.default_rng(seed)
    cases = []
    cases.append((np.array([[1, -2], [3, 4]], dtype=np.int8),
                  np.array([[5, 6], [-7, 8]], dtype=np.int8)))
    full = np.full((16, 64), -128, dtype=np.int8)
    cases.append((full, full.T.copy()))
    cases.append((random_int8(rng, (1, 1)), random_int8(rng, (1, 1))))
    for _ in range(n_random):
        M, K, N = (int(x) for x in rng.integers(1, 33, size=3))
        cases.append((random_int8(rng, (M, K)), random_int8(rng, (K, N))))

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        np.array([len(cases)], dtype="<i4").tofile(f)
        for A, B in cases:
            write_case(f, A, B)
    print(f"wrote {len(cases)} cases to {out_path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "build/matmul_vectors.bin")