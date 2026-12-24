"""Bit-accurate behavior of the mat8 INT8 matrix-multiply tile.

The hardware accumulates in a fixed-width accumulator that wraps modulo
2**acc_width. The golden model below implements that rule directly. The
reference model implements it a second, independent way so the verifier
can cross-check one against the other.
"""

from __future__ import annotations

import random


def wrap_to_signed(value: int, width: int) -> int:
    """Wrap `value` to a signed two's-complement integer of `width` bits."""
    mod = 1 << width
    v = value % mod
    if v >= (mod >> 1):
        v -= mod
    return v


def golden_matmul(a: list[list[int]], b: list[list[int]], acc_width: int) -> list[int]:
    """Return C = A @ B as a flat row-major list, wrapped to acc_width."""
    n = len(a)
    out = [0] * (n * n)
    for i in range(n):
        for j in range(n):
            acc = 0
            for k in range(n):
                acc += int(a[i][k]) * int(b[k][j])
            out[i * n + j] = wrap_to_signed(acc, acc_width)
    return out


def reference_matmul(a: list[list[int]], b: list[list[int]], acc_width: int) -> list[int]:
    """Independent implementation used to verify the golden model."""
    n = len(a)
    mod = 1 << acc_width
    half = mod >> 1
    cols = [[b[k][j] for k in range(n)] for j in range(n)]
    flat: list[int] = []
    for i in range(n):
        for j in range(n):
            total = sum(x * y for x, y in zip(a[i], cols[j]))
            r = total % mod
            if r >= half:
                r -= mod
            flat.append(r)
    return flat


def exact_matmul(a: list[list[int]], b: list[list[int]]) -> list[int]:
    """Exact Python-int product. Used as the accuracy ground truth."""
    n = len(a)
    flat: list[int] = []
    for i in range(n):
        for j in range(n):
            flat.append(sum(int(a[i][k]) * int(b[k][j]) for k in range(n)))
    return flat


def random_matrix(n: int, rng: random.Random, lo: int = -128, hi: int = 127) -> list[list[int]]:
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]
