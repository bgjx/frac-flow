import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from fracflow.random import make_seed_sequence, seed_lineage, spawn_generators


def test_same_seed_gives_identical_streams():
    a = [g.random(5) for g in spawn_generators(1234, 3)]
    b = [g.random(5) for g in spawn_generators(1234, 3)]
    for x, y in zip(a, b, strict=True):
        np.testing.assert_array_equal(x, y)


def test_streams_are_distinct_and_seed_dependent():
    first, second = (g.random(5) for g in spawn_generators(1234, 2))
    assert not np.array_equal(first, second)
    other = spawn_generators(4321, 1)[0].random(5)
    assert not np.array_equal(first, other)


def test_zero_generators_is_allowed():
    assert spawn_generators(1, 0) == []


def test_seed_sequence_is_returned_unchanged():
    sequence = np.random.SeedSequence(9)
    assert make_seed_sequence(sequence) is sequence


@pytest.mark.parametrize("bad", [1.5, "7", None, True])
def test_non_integer_seed_is_rejected(bad):
    with pytest.raises(TypeError, match="seed must be"):
        make_seed_sequence(bad)


def test_negative_seed_and_count_are_rejected():
    with pytest.raises(ValueError, match="non-negative"):
        make_seed_sequence(-1)
    with pytest.raises(ValueError, match="non-negative"):
        spawn_generators(1, -1)


def test_lineage_rebuilds_the_identical_stream():
    child = make_seed_sequence(77).spawn(3)[2]
    lineage = seed_lineage(child)
    rebuilt = np.random.SeedSequence(
        lineage["entropy"], spawn_key=tuple(lineage["spawn_key"])
    )
    np.testing.assert_array_equal(
        np.random.default_rng(child).random(4), np.random.default_rng(rebuilt).random(4)
    )


@given(seed=st.integers(min_value=0, max_value=2**63), n=st.integers(0, 8))
def test_spawning_is_reproducible_for_any_seed(seed, n):
    first = [g.integers(0, 2**32) for g in spawn_generators(seed, n)]
    second = [g.integers(0, 2**32) for g in spawn_generators(seed, n)]
    assert first == second
