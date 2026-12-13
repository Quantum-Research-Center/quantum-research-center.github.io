#!/usr/bin/env python3
"""Recompute the small calculations stated in the Tensor Geometry chapters.

Run: python3 education/tensor-geometry/tools/check_examples.py
Each check prints one line; any failure raises AssertionError.
"""
from itertools import product

import numpy as np


def e(i, d):
    v = np.zeros(d)
    v[i] = 1
    return v


def outer(*vs):
    out = vs[0]
    for v in vs[1:]:
        out = np.multiply.outer(out, v)
    return out


def shared(q, parties=3):
    """The shared label Delta(q): one q-valued label seen by every party."""
    return sum(outer(*[e(s, q)] * parties) for s in range(q))


def matmul(n):
    """T_n = sum e_ij (x) e_jk (x) e_ki, each party's pair flattened to one index."""
    T = np.zeros((n * n,) * 3)
    for i, j, k in product(range(n), repeat=3):
        T[i * n + j, j * n + k, k * n + i] = 1
    return T


def cut_ranks(T):
    """Ranks of the flattenings A|BC, B|CA, C|AB."""
    a, b, c = T.shape
    return (np.linalg.matrix_rank(T.reshape(a, b * c)),
            np.linalg.matrix_rank(T.transpose(1, 2, 0).reshape(b, c * a)),
            np.linalg.matrix_rank(T.transpose(2, 0, 1).reshape(c, a * b)))


def restrict(T, A, B, C):
    return np.einsum('ai,bj,ck,ijk->abc', A, B, C, T)


W = outer(e(1, 2), e(0, 2), e(0, 2)) + outer(e(0, 2), e(1, 2), e(0, 2)) + outer(e(0, 2), e(0, 2), e(1, 2))


def chapter1():
    # Independent shared labels multiply: Delta(2) (x) Delta(2) is Delta(4) after grouping each party's pair.
    D2 = shared(2)
    grouped = np.einsum('abc,def->adbecf', D2, D2).reshape(4, 4, 4)
    assert np.array_equal(grouped, shared(4))
    # T_n is the product of three wires: i between A and C, j between A and B, k between B and C.
    n = 3
    support = {tuple(int(x) for x in idx) for idx in np.argwhere(matmul(n))}
    assert len(support) == n ** 3
    # Contracting with X at A, Y at B, Z at C gives tr(XYZ) under the pairing <e_ij, X> = X_ij.
    rng = np.random.default_rng(1)
    X, Y, Z = (rng.normal(size=(n, n)) for _ in range(3))
    value = np.einsum('abc,a,b,c->', matmul(n), X.reshape(-1), Y.reshape(-1), Z.reshape(-1))
    assert np.isclose(value, np.trace(X @ Y @ Z))
    # Joining two wires A-B and B-C at B leaves a wire A-C.
    q = 3
    wire = np.eye(q)
    assert np.array_equal(np.einsum('as,sc->ac', wire, wire), wire)
    print('Chapter 1: shared labels multiply, T_3 has 27 entries and computes tr(XYZ), joined wires make a wire.')


STRASSEN = [  # (coefficients on X, on Y, product's contribution to each entry of XY)
    ({(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}),
    ({(1, 0): 1, (1, 1): 1}, {(0, 0): 1}, {(1, 0): 1, (1, 1): -1}),
    ({(0, 0): 1}, {(0, 1): 1, (1, 1): -1}, {(0, 1): 1, (1, 1): 1}),
    ({(1, 1): 1}, {(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (1, 0): 1}),
    ({(0, 0): 1, (0, 1): 1}, {(1, 1): 1}, {(0, 0): -1, (0, 1): 1}),
    ({(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (0, 1): 1}, {(1, 1): 1}),
    ({(0, 1): 1, (1, 1): -1}, {(1, 0): 1, (1, 1): 1}, {(0, 0): 1}),
]


def chapter2():
    # Strassen's seven products multiply 2x2 matrices exactly.
    rng = np.random.default_rng(2)
    X, Y = rng.normal(size=(2, 2)), rng.normal(size=(2, 2))
    out = np.zeros((2, 2))
    for a, b, c in STRASSEN:
        m = sum(v * X[p] for p, v in a.items()) * sum(v * Y[p] for p, v in b.items())
        for p, v in c.items():
            out[p] += v * m
    assert np.allclose(out, X @ Y)
    # The same seven terms are a rank-7 decomposition of T_2: the third factor pairs (XY)_ik with e_ki.
    T = np.zeros((4, 4, 4))
    for a, b, c in STRASSEN:
        u, v, w = np.zeros(4), np.zeros(4), np.zeros(4)
        for (i, j), x in a.items(): u[2 * i + j] = x
        for (j, k), x in b.items(): v[2 * j + k] = x
        for (i, k), x in c.items(): w[2 * k + i] = x
        T += outer(u, v, w)
    assert np.array_equal(T, matmul(2))
    # Restriction: rank-r decompositions are restrictions of Delta(r); a shared label restricts to a wire.
    wire = np.einsum('ab,c->abc', np.eye(2), e(0, 1))
    assert np.array_equal(restrict(shared(2), np.eye(2), np.eye(2), np.ones((1, 2))), wire)
    # Cut ranks quoted in Section 2.3.
    assert cut_ranks(shared(2)) == (2, 2, 2)
    assert cut_ranks(wire) == (2, 2, 1)
    assert cut_ranks(matmul(2)) == (4, 4, 4)
    assert cut_ranks(W) == (2, 2, 2)
    # Restriction never raises a cut rank: random local maps on T_2.
    for _ in range(20):
        A, B, C = (rng.normal(size=(3, 4)) for _ in range(3))
        assert all(x <= y for x, y in zip(cut_ranks(restrict(matmul(2), A, B, C)), cut_ranks(matmul(2))))
    # W has no rank-two decomposition: the pencil s*M0 + t*M1 of its slices has det = -s^2,
    # so it contains only one rank-one direction, while two independent rank-one terms would give two.
    M0, M1 = W[0], W[1]
    for s, t in [(1, 0), (1, 2), (2, -1), (0.3, 5)]:
        assert np.isclose(np.linalg.det(s * M0 + t * M1), -s * s)
    # Border rank: ((e0 + eps e1)^{x3} - e0^{x3}) / eps -> W, with error eps (W-part) and eps^2 (e111).
    for eps in (0.5, 0.1, 0.01):
        f = e(0, 2) + eps * e(1, 2)
        T_eps = (outer(f, f, f) - outer(e(0, 2), e(0, 2), e(0, 2))) / eps
        assert np.isclose(T_eps[0, 1, 1], eps) and np.isclose(T_eps[1, 1, 1], eps ** 2)
        assert np.isclose(np.abs(T_eps - W).max(), eps)
    print('Chapter 2: Strassen gives rank(T_2) <= 7, cut ranks (2,2,2), (2,2,1), (4,4,4), (2,2,2), W has rank 3 and border rank 2.')


if __name__ == '__main__':
    chapter1()
    chapter2()
