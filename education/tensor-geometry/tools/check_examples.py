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


def diagonal(q, parties=3):
    """The diagonal tensor Delta(q): the indicator of {(s, ..., s)} in [q]^parties."""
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
    # Products of diagonal tensors: Delta(2) (x) Delta(2) is Delta(4) after grouping each party's pair.
    D2 = diagonal(2)
    grouped = np.einsum('abc,def->adbecf', D2, D2).reshape(4, 4, 4)
    assert np.array_equal(grouped, diagonal(4))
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
    print('Chapter 1: diagonal tensors multiply, T_3 has 27 entries and computes tr(XYZ), joined wires make a wire.')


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
    # Restriction: rank-r decompositions are restrictions of Delta(r); a diagonal tensor restricts to a wire.
    wire = np.einsum('ab,c->abc', np.eye(2), e(0, 1))
    assert np.array_equal(restrict(diagonal(2), np.eye(2), np.eye(2), np.ones((1, 2))), wire)
    # Cut ranks quoted in Section 2.3.
    assert cut_ranks(diagonal(2)) == (2, 2, 2)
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


def binary_entropy(p):
    return 0.0 if p <= 0 or p >= 1 else -p * np.log2(p) - (1 - p) * np.log2(1 - p)


def kron3(X, Y):
    """Tensor product of two three-party tensors, grouping each party's pair of indices."""
    a, b, c = X.shape
    d, e_, f = Y.shape
    return np.einsum('abc,def->adbecf', X, Y).reshape(a * d, b * e_, c * f)


def chapter3():
    # T_2 (x) T_2 is T_4 once each party writes its pair of 2x2 positions as one 4x4 position.
    big = kron3(matmul(2), matmul(2))
    # party index (i1 j1),(i2 j2) -> (i1 i2, j1 j2) in T_4; permute each axis accordingly.
    perm = np.zeros(16, dtype=int)
    for i1, j1, i2, j2 in product(range(2), repeat=4):
        perm[(2 * i1 + j1) * 4 + (2 * i2 + j2)] = (2 * i1 + i2) * 4 + (2 * j1 + j2)
    T4 = np.zeros((16, 16, 16))
    for x, y, z in np.argwhere(big):
        T4[perm[x], perm[y], perm[z]] = 1
    assert np.count_nonzero(big) == 64 and np.array_equal(T4, matmul(4))
    # Interpolation: W = P(1) - P(-1)/3 - P(2)/6 with P(eps) = f(x)3 - e1(x)3, f = e1 + eps e2.
    def P(eps):
        f = e(0, 2) + eps * e(1, 2)
        return outer(f, f, f) - outer(e(0, 2), e(0, 2), e(0, 2))
    assert np.allclose(P(1) - P(-1) / 3 - P(2) / 6, W)
    # m = 2: W(x)W is the constant term of (P(eps)/eps)^(x2), recovered from 2m+1 = 5 evaluations.
    pts = [1, -1, 2, -2, 3]
    WW = kron3(W, W)
    rebuilt = np.zeros_like(WW)
    for k, x in enumerate(pts):
        weight = np.prod([(0 - y) / (x - y) for j, y in enumerate(pts) if j != k])
        rebuilt += weight * kron3(P(x), P(x)) / x ** 2
    assert np.allclose(rebuilt, WW)
    assert cut_ranks(WW) == (4, 4, 4)
    assert 21 * 1024 == 21504 and np.isclose(21504 ** 0.1, 2.71, atol=0.005)
    print('Chapter 3: T_2 (x) T_2 = T_4, W = P(1) - P(-1)/3 - P(2)/6, W(x)W from five evaluations, 21504^(1/10) = 2.71.')


def chapter4():
    # Support functional bound for W at uniform weights: max of mean h(p_i) on the simplex is h(1/3).
    best = max((binary_entropy(a) + binary_entropy(b) + binary_entropy(1 - a - b)) / 3
               for a in np.linspace(0, 1, 301) for b in np.linspace(0, 1, 301) if a + b <= 1 + 1e-12)
    assert np.isclose(best, binary_entropy(1 / 3)) and np.isclose(binary_entropy(1 / 3), np.log2(3) - 2 / 3)
    assert round(binary_entropy(1 / 3), 3) == 0.918 and round(2 ** binary_entropy(1 / 3), 2) == 1.89
    # Weights (1,0,0) and (1/2,1/2,0) give the bound 2.
    assert np.isclose(max(binary_entropy(p) for p in np.linspace(0, 1, 101)), 1)
    # Gauge points of T_{a,b,c} = E_CA(a) (x) E_AB(b) (x) E_BC(c) are ab, bc, ca.
    a, b, c = 2, 3, 4
    T = np.zeros((a * b, b * c, c * a))
    for i, j, k in product(range(a), range(b), range(c)):
        T[i * b + j, j * c + k, k * a + i] = 1
    assert cut_ranks(T) == (a * b, b * c, c * a)
    # Projecting W at C onto e_1 leaves a wire between A and B (in another basis).
    assert np.linalg.matrix_rank(W[:, :, 0]) == 2
    # Joining E_AB(2) and E_BC(2) at B (keep agreeing bits) gives the diagonal bit.
    pair = np.einsum('ab,cd->abcd', np.eye(2), np.eye(2))  # indices a(A), b(B1), c(B2), d(C)
    keep = np.zeros((2, 2, 2))  # B: (b, c) -> s if b = c = s
    for s in range(2):
        keep[s, s, s] = 1
    assert np.array_equal(np.einsum('abcd,sbc->asd', pair, keep), diagonal(2))
    print('Chapter 4: h(1/3) = log2 3 - 2/3 = 0.918, gauge points of T_{2,3,4} are (6,12,8), two wires make a diagonal bit.')


def width(points, steps=20000):
    """Half the integral over directions of the projected range: the width W(S)."""
    phis = (np.arange(steps) + 0.5) * np.pi / steps
    u = np.stack([np.cos(phis), np.sin(phis)], axis=1)
    proj = u @ np.array(points, dtype=float).T
    return 0.5 * np.sum(proj.max(axis=1) - proj.min(axis=1)) * np.pi / steps


def chapter5():
    A, B, C = (0, 0), (4, 0), (0, 3)
    assert np.isclose(width([A, B]), 4, atol=1e-6) and np.isclose(width([A, B, C]), 6, atol=1e-6)
    # Range equals half the sum of the projected sides, for every direction.
    for phi in np.linspace(0, np.pi, 37):
        u = np.array([np.cos(phi), np.sin(phi)])
        p = [u @ np.array(x) for x in (A, B, C)]
        assert np.isclose(max(p) - min(p), 0.5 * (abs(p[0] - p[1]) + abs(p[1] - p[2]) + abs(p[2] - p[0])))
    # Unit square: width 2; four collinear sites 0, 1, 3, 7: width 7; segment (0,0)-(2,0) plus (1,1): 1 + sqrt 2.
    assert np.isclose(width([(0, 0), (1, 0), (1, 1), (0, 1)]), 2, atol=1e-6)
    assert np.isclose(width([(0, 0), (1, 0), (3, 0), (7, 0)]), 7, atol=1e-6)
    assert np.isclose(width([(0, 0), (2, 0), (1, 1)]), 1 + np.sqrt(2), atol=1e-6)
    # Gaussian form for a segment: sqrt(2 pi) E max(0, L g) = L.
    rng = np.random.default_rng(5)
    g = rng.normal(size=400000)
    assert abs(np.sqrt(2 * np.pi) * np.maximum(0, 3 * g).mean() - 3) < 0.02
    # Flattening rank of a product of diagonal tensors is the product of crossing dimensions.
    X = np.einsum('ab,c->abc', np.eye(3), np.ones(1))            # diagonal on {A, B}, d = 3
    Y = np.einsum('a,bc->abc', np.ones(1), np.eye(2))            # diagonal on {B, C}, d = 2
    assert cut_ranks(kron3(X, Y)) == (3, 6, 2)
    # Three collinear sites: the direct sum has rank d+1 on both kinds of cut, and 2 log(d+1) > log d + 2.
    for d in range(2, 30):
        assert 2 * np.log2(d + 1) > np.log2(d) + 2
    assert np.isclose(2 * np.log2(3), 3.1699, atol=1e-4)
    # Square with two midline cuts: geometric means sqrt2, sqrt2 and 3 for U, V, U+V.
    assert np.isclose(np.sqrt(2 * 1), np.sqrt(2)) and np.sqrt(3 * 3) == 3
    print('Chapter 5: wire = length, 3-4-5 triangle has width 6, range = half the projected sides, cut ranks of diagonal products multiply.')


def chapter6():
    # Equilateral side 1: diameter 1 <= width 3/2 <= Steiner tree sqrt 3.
    tri = [(0, 0), (1, 0), (0.5, np.sqrt(3) / 2)]
    assert np.isclose(width(tri), 1.5, atol=1e-6) and 1 < 1.5 < np.sqrt(3)
    # Price compatibility, detours and the difference hexagon.
    assert np.isclose(1.5 * np.log2(2 ** (2 / 3)), 1)
    for h in [0, 0.2, np.sqrt(3) / 2, 1.2]:
        delta = width([(0, 0), (1, 0), (0.5, h)]) - 1
        assert np.isclose(delta, h ** 2 / (np.hypot(0.5, h) + 0.5), atol=1e-6)
    triangle = np.array([(0, 0), (4, 0), (0, 3)])
    edges = np.roll(triangle, -1, axis=0) - triangle
    differences = {tuple(a - b) for a, b in product(triangle, repeat=2)}
    assert differences == {tuple(choice @ edges) for choice in product([0, 1], repeat=3)}
    assert np.isclose(width(list(differences)), 12, atol=1e-6)
    # Coefficient selection followed by the local exponent test recovers an independent wire.
    for d in (2, 3, 5):
        survivors = set()
        for h, u, v, g in product(range(d), repeat=4):
            degree = (d - 1 - h + u) + (d - 1 - v) + g
            assert 0 <= degree <= 4 * (d - 1)
            if degree == 2 * (d - 1):
                weight = (2 * h * u - h ** 2) - 2 * h * v + g ** 2
                assert weight == (g - h) ** 2
                if weight == 0:
                    survivors.add((h, u, v, g))
        assert survivors == {(h, u, u, h) for h, u in product(range(d), repeat=2)}
    # Copying bound example: append z at distance 1 beyond C on the line from the centre.
    z = (0.5, np.sqrt(3) / 2 + 1)
    w2 = width(tri + [z])
    assert np.isclose(w2, 0.5 * (1 + 2 * np.hypot(0.5, np.sqrt(3) / 2 + 1)), atol=1e-6)
    assert round(w2, 2) == 2.43 and round(w2 - 1.5, 2) == 0.93
    # Tripod: arms a give distances a_x + a_y, and total arm length is half the perimeter.
    for d in [(3, 4, 5), (2, 2, 2), (2, 3, 3)]:
        ab, bc, ca = d
        arms = ((ab + ca - bc) / 2, (ab + bc - ca) / 2, (bc + ca - ab) / 2)
        assert min(arms) >= 0 and np.isclose(sum(arms), sum(d) / 2)
    # Unit arms: perimeter 6, diagonal bit 8/3 gives 9/4; extreme point: arms 3/8, wires 3/4, perimeter 9/4.
    assert np.isclose(6 / (8 / 3), 9 / 4) and np.isclose(3 * 0.75, 9 / 4) and np.isclose(1 / (9 / 8), 8 / 9)
    print('Chapter 6: 1 <= 3/2 <= sqrt3, copying beyond C costs at most 0.93, a tripod with diagonal bit 8/3 gives 9/4.')


def reduced_spectrum(T, party):
    psi = T / np.linalg.norm(T)
    M = np.moveaxis(psi, party, 0).reshape(psi.shape[party], -1)
    return np.sort(np.linalg.eigvalsh(M @ M.conj().T))[::-1]


def chapter7():
    assert np.allclose(reduced_spectrum(W, 0), [2 / 3, 1 / 3])
    assert np.allclose(reduced_spectrum(diagonal(2), 1), [0.5, 0.5])
    epr = np.einsum('ab,c->abc', np.eye(2), e(0, 2))
    lam = [reduced_spectrum(epr, p)[0] for p in range(3)]
    assert np.allclose(lam, [0.5, 0.5, 1]) and np.isclose(sum(lam), 2)
    # The W polytope is {sum of largest eigenvalues >= 2} inside the GHZ double pyramid; the best spread point is (2/3,2/3,2/3).
    best = max(np.mean([binary_entropy(1 - x) for x in (a, b, 2 - a - b)])
               for a in np.linspace(0.5, 1, 201) for b in np.linspace(0.5, 1, 201) if 0.5 <= 2 - a - b <= 1)
    assert np.isclose(best, binary_entropy(1 / 3))
    # Normalized T_n has maximally mixed marginals: entropy 2 log2 n each, so F(T_n) = n^2 for every theta.
    for p in range(3):
        assert np.allclose(reduced_spectrum(matmul(2), p), 0.25)
    assert np.isclose(2 + 2 ** binary_entropy(1 / 3), 3.89, atol=0.005)
    print('Chapter 7: W marginals (2/3, 1/3), EPR corner sums to 2, best spread of W is h(1/3), T_2 marginals maximally mixed.')


def chapter8():
    assert 99 ** 2 - 2 * 70 ** 2 == 1 and abs(99 - 70 * np.sqrt(2) - 0.00505) < 1e-5
    assert round(abs(41 - 29 * np.sqrt(2)), 4) == 0.0122 and round(abs(17 - 12 * np.sqrt(2)), 4) == 0.0294
    # Repeated identity tiles share rows and columns. A divisible perturbation can raise rank.
    tiles = np.tile(np.eye(2), (2, 2))
    assert np.linalg.matrix_rank(tiles) == 2 and np.sum(tiles ** 2) == 8
    assert np.linalg.matrix_rank(tiles - 8 * np.eye(4)) == 4
    # Verify the trace example and signs of the residuals at two precisions.
    rho = 99 - 70 * np.sqrt(2)
    for scale, expected in [(1, 0), (256, -1 / 256)]:
        A = 199 - rho
        Z = round(-A * scale) / scale
        L = -A - Z - rho
        assert np.isclose(L, expected) and np.isclose(Z + 200 + L, 1)
    # Equation (1.1) on a unit triangle, solved for the total network cost.
    for n, eps, b, q, m, total in [(64, .01, 2, 64, 4, None), (16, 0, 0, 1, 4, 18.623)]:
        eta = np.log2(1 + 3 * eps) + b / (b + q)
        price = 1.5 * n - (eta * n * np.log2(8) + 1.5 * np.log2(3)) / (1 - eta)
        minimum = price - 1.5 * np.log2(m)
        if total is None:
            assert round(minimum / n, 3) == 1.177
        else:
            assert round(minimum, 3) == total
    # The two-error rank bound at r = 8, eps = 0.1, q = 20, b = 2 is 7.15.
    r, eps, q, b = 8, 0.1, 20, 2
    bound = (1 - eps ** 2) * r * (q - np.log2(1 + eps / np.sqrt(1 - eps ** 2))) / (q + b)
    assert round(bound, 2) == 7.15
    # A random instance: Y = I_r, G divisible by 2^q, Z dyadic with b bits; the rank of Z respects the bound.
    rng = np.random.default_rng(8)
    for _ in range(50):
        r, q, b = 6, 6, 2
        Gm = (2 ** q) * rng.integers(-3, 4, size=(r, r))
        Lm = rng.normal(scale=0.05, size=(r, r))
        Z = np.round((np.eye(r) - Gm - Lm) * 2 ** b) / 2 ** b
        L = np.eye(r) - Gm - Z
        eps = np.linalg.norm(L) / np.sqrt(r)
        if eps < 1:
            rhs = (1 - eps ** 2) * r * (q - np.log2(1 + eps / np.sqrt(1 - eps ** 2))) / (q + b)
            assert np.linalg.matrix_rank(Z) >= rhs - 1e-9
    # det of I_2 - 2^q J is 1 - 2^(q+1).
    for q in range(1, 8):
        assert round(np.linalg.det(np.eye(2) - 2 ** q * np.ones((2, 2)))) == 1 - 2 ** (q + 1)
    # Little Coppersmith-Winograd tensor: every cut rank is d; it is a sum of three wires with a fixed vector opposite.
    for d in range(2, 7):
        U = np.zeros((d, d, d))
        for j in range(1, d):
            U[0, j, j] = U[j, 0, j] = U[j, j, 0] = 1
        assert cut_ranks(U) == (d, d, d)
    U2 = np.zeros((2, 2, 2)); U2[0, 1, 1] = U2[1, 0, 1] = U2[1, 1, 0] = 1
    assert np.array_equal(U2[::-1, ::-1, ::-1], W)
    gap = lambda d: 1.5 * np.log2(d) - np.log2(d - 1) - 1.5 * np.log2(3)
    assert gap(24) < 0 < gap(25) and round(gap(64), 3) == 0.645
    print('Chapter 8: 99^2 - 2*70^2 = 1, two-error bound 7.15, little CW has cut ranks d, its price gap opens at d = 25.')


def chapter9():
    # Cut conditions for EPR pairs -> GHZ: 1/2 on each side meets every cut; the sum of the three inequalities forces 3/2.
    x = {'AB': .5, 'BC': .5, 'CA': .5}
    assert x['AB'] + x['CA'] >= 1 and x['AB'] + x['BC'] >= 1 and x['BC'] + x['CA'] >= 1 and sum(x.values()) == 1.5
    assert round(2 / np.log2(7), 2) == 0.71 and round(2 / 2.371, 2) == 0.84 and round(8 / 9, 2) == 0.89
    # A path of three EPR pairs on a square makes a four-party diagonal bit.
    path = np.einsum('ab,cd,ef->abcdef', np.eye(2), np.eye(2), np.eye(2))  # A, B1, B2, C1, C2, D
    keep = np.zeros((2, 2, 2)); keep[0, 0, 0] = keep[1, 1, 1] = 1
    ghz4 = np.einsum('abcdef,sbc,tde->astf', path, keep, keep)
    target = np.zeros((2, 2, 2, 2)); target[0, 0, 0, 0] = target[1, 1, 1, 1] = 1
    assert np.array_equal(ghz4, target)
    assert np.isclose(width([(0, 0), (1, 0), (1, 1), (0, 1)]), 2, atol=1e-6) and round(1 + np.sqrt(3), 3) == 2.732
    pent = [(np.cos(2 * np.pi * k / 5), np.sin(2 * np.pi * k / 5)) for k in range(5)]
    side = np.hypot(pent[0][0] - pent[1][0], pent[0][1] - pent[1][1])
    assert np.isclose(width(pent) / side, 2.5, atol=1e-6)
    print('Chapter 9: cut LP gives 3/2, round-trip efficiencies 0.71, 0.84, 0.89, three pairs make a four-party diagonal bit.')


if __name__ == '__main__':
    for check in (chapter1, chapter2, chapter3, chapter4, chapter5, chapter6, chapter7, chapter8, chapter9):
        check()
