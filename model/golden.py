import numpy as np

INT8_MIN, INT8_MAX = -128, 127

def matmul_naive(A, B):
    M, K = A.shape

    K2, N = B.shape
    assert K==K2

    C = np.zeros((M,N), dtype=np.int64)

    for i in range(M):
        for j in range(N):
            acc = 0
            for k in range(K):
                acc += int(A[i,k])*int(B[k,j])
            C[i,j] = acc
    return C

def matmul_int8(A,B):
    assert A.dtype == np.int8 and B.dtype == np.int8
    assert A.shape[1] == B.shape[0]
    return A.astype(np.int32) @ B.astype(np.int32)

def requantize(acc, multiplier, shift):
    assert acc.dtype == np.int32
    prod = acc.astype(np.int64)*multiplier
    if shift > 0:
        prod = (prod + (1<<(shift-1))) >> shift
    
    return np.clip(prod, INT8_MIN, INT8_MAX).astype(np.int8)

def linear_int8(x,W, bias,multiplier, shift):
    assert bias.dtype == np.int32
    assert bias.shape == (W.shape[1],)

    prod = matmul_int8(x,W)
    prod = prod + bias
    return requantize(prod,multiplier, shift)



if __name__ == "__main__":
    rng = np.random.default_rng(0)

    A = np.array([[1, -2], [3, 4]], dtype=np.int8)
    B = np.array([[5, 6], [-7, 8]], dtype=np.int8)
    print("hand test:\n", matmul_int8(A, B))

    for trial in range(200):
        M, K, N = rng.integers(1, 17, size=3)
        A = rng.integers(-128, 128, size=(M, K), dtype=np.int8)
        B = rng.integers(-128, 128, size=(K, N), dtype=np.int8)
        assert np.array_equal(matmul_int8(A, B), matmul_naive(A, B))

    A = np.full((4, 4), -128, dtype=np.int8)
    print("extreme:", matmul_int8(A, A)[0, 0], "(expected 65536)")

    acc = np.array([1000, -1000, 100000, 3], dtype=np.int32)
    print("requant:", requantize(acc, multiplier=1, shift=4))
    print("all tests passed")
