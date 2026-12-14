"""Reproducible random-number streams (decision D-014).

FracFlow never uses global random state. Stochastic functions take a
:class:`numpy.random.Generator`, and ensembles derive one statistically independent
generator per realisation from a single root :class:`numpy.random.SeedSequence`. The
root entropy and each child's spawn key are enough to reproduce any realisation, so
they are stored in the provenance of every result (see :func:`seed_lineage`).

>>> from fracflow.random import spawn_generators
>>> first, second = spawn_generators(20261213, 2)
>>> bool(first.random() != second.random())
True
>>> a = spawn_generators(20261213, 2)[0].random()
>>> b = spawn_generators(20261213, 2)[0].random()
>>> a == b
True
"""

from __future__ import annotations

import numpy as np

__all__ = ["make_seed_sequence", "seed_lineage", "spawn_generators"]


def make_seed_sequence(seed: int | np.random.SeedSequence) -> np.random.SeedSequence:
    """Return a :class:`~numpy.random.SeedSequence` for an explicit seed.

    Parameters
    ----------
    seed : int or numpy.random.SeedSequence
        A non-negative integer, or an existing sequence that is returned unchanged.
        There is deliberately no ``None`` option: every stochastic experiment must be
        reproducible.

    Returns
    -------
    numpy.random.SeedSequence
        The sequence to spawn streams from.

    Raises
    ------
    TypeError
        If ``seed`` is not an integer or a ``SeedSequence`` (``bool`` is rejected).
    ValueError
        If ``seed`` is a negative integer.

    Examples
    --------
    >>> make_seed_sequence(7).entropy
    7
    """
    if isinstance(seed, np.random.SeedSequence):
        return seed
    if isinstance(seed, bool) or not isinstance(seed, int | np.integer):
        msg = f"seed must be an int or SeedSequence, got {type(seed).__name__}"
        raise TypeError(msg)
    if seed < 0:
        msg = f"seed must be non-negative, got {seed}"
        raise ValueError(msg)
    return np.random.SeedSequence(int(seed))


def spawn_generators(
    seed: int | np.random.SeedSequence, n: int
) -> list[np.random.Generator]:
    """Create ``n`` independent, reproducible generators from one seed.

    Parameters
    ----------
    seed : int or numpy.random.SeedSequence
        Root seed. An integer always yields the same streams. A ``SeedSequence`` passed
        in is advanced by spawning (NumPy tracks the number of children), so spawning
        twice from the same object gives different, still independent, streams.
    n : int
        Number of generators. Must be non-negative.

    Returns
    -------
    list of numpy.random.Generator
        ``n`` generators, one per realisation.

    Raises
    ------
    ValueError
        If ``n`` is negative.

    Examples
    --------
    >>> len(spawn_generators(1, 3))
    3
    """
    if n < 0:
        msg = f"n must be non-negative, got {n}"
        raise ValueError(msg)
    children = make_seed_sequence(seed).spawn(n)
    return [np.random.default_rng(child) for child in children]


def seed_lineage(seed: np.random.SeedSequence) -> dict[str, object]:
    """Describe a seed sequence for provenance records.

    Parameters
    ----------
    seed : numpy.random.SeedSequence
        The root sequence or one of its spawned children.

    Returns
    -------
    dict
        JSON-serialisable mapping with ``entropy`` (int or list of int) and
        ``spawn_key`` (list of int). ``SeedSequence(entropy, spawn_key=spawn_key)``
        rebuilds the identical stream.

    Examples
    --------
    >>> child = make_seed_sequence(5).spawn(1)[0]
    >>> seed_lineage(child)
    {'entropy': 5, 'spawn_key': [0]}
    """
    entropy = seed.entropy
    if entropy is None:  # pragma: no cover - SeedSequence always records its entropy
        msg = "seed sequence has no recorded entropy"
        raise ValueError(msg)
    if not isinstance(entropy, int):
        entropy = [int(value) for value in entropy]
    return {"entropy": entropy, "spawn_key": [int(k) for k in seed.spawn_key]}
