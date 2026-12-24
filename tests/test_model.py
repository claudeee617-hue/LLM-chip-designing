import random

from chipforge.design.model import (
    exact_matmul,
    golden_matmul,
    random_matrix,
    reference_matmul,
    wrap_to_signed,
)


def test_wrap_to_signed_boundaries():
    assert wrap_to_signed(127, 8) == 127
    assert wrap_to_signed(128, 8) == -128
    assert wrap_to_signed(-129, 8) == 127
    assert wrap_to_signed(65535, 16) == -1


def test_golden_matches_reference_on_random_inputs():
    rng = random.Random(0)
    for width in (16, 24, 32):
        a = random_matrix(8, rng)
        b = random_matrix(8, rng)
        assert golden_matmul(a, b, width) == reference_matmul(a, b, width)


def test_exact_matches_golden_when_no_overflow():
    rng = random.Random(1)
    a = random_matrix(4, rng)
    b = random_matrix(4, rng)
    assert golden_matmul(a, b, 32) == exact_matmul(a, b)


def test_small_accumulator_overflows():
    a = [[127] * 4 for _ in range(4)]
    b = [[127] * 4 for _ in range(4)]
    expected_exact = 127 * 127 * 4  # 64516, above int16 max 32767
    assert exact_matmul(a, b)[0] == expected_exact
    got = golden_matmul(a, b, 16)[0]
    assert got == expected_exact - 65536  # wrapped in 16 bits -> -1020
    assert got != expected_exact
