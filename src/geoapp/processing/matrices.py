"""Matrix allocation helpers.

Most geophysical workflows start by allocating arrays that are filled in later:
a design (Jacobian) matrix for an inversion, a Green's function matrix, a travel-time
table or a covariance matrix. The helpers here create them in one validated step.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from numpy.typing import DTypeLike

__all__ = ["zeros_matrix"]


def zeros_matrix(
    n_rows: int,
    n_cols: int,
    dtype: DTypeLike = np.float64,
) -> np.ndarray:
    """Create a 2-D matrix filled with zeros.

    Thin, validated wrapper around :func:`numpy.zeros` for the common case of
    allocating a matrix that is filled in afterwards, for example a design matrix
    ``G`` in a linear inverse problem ``d = G m``.

    Parameters
    ----------
    n_rows : int
        Number of rows, for example the number of observations. Must be positive.
    n_cols : int
        Number of columns, for example the number of model parameters. Must be
        positive.
    dtype : numpy.typing.DTypeLike, optional
        Data type of the matrix. Defaults to ``numpy.float64``. Use a complex type
        for frequency-domain quantities.

    Returns
    -------
    numpy.ndarray
        Array of shape ``(n_rows, n_cols)`` filled with zeros.

    Raises
    ------
    TypeError
        If ``n_rows`` or ``n_cols`` is not an integer.
    ValueError
        If ``n_rows`` or ``n_cols`` is not positive.

    See Also
    --------
    numpy.zeros : General N-dimensional zero-filled array.
    numpy.zeros_like : Zero-filled array with the shape and type of another array.

    Notes
    -----
    The matrix is stored in C (row-major) order, the NumPy default.

    Examples
    --------
    Allocate a design matrix for 4 observations and 3 model parameters:

    >>> from geoapp.processing import zeros_matrix
    >>> G = zeros_matrix(4, 3)
    >>> G.shape
    (4, 3)
    >>> G.dtype
    dtype('float64')

    Complex-valued matrix, for example a frequency-domain operator:

    >>> zeros_matrix(2, 2, dtype=complex)
    array([[0.+0.j, 0.+0.j],
           [0.+0.j, 0.+0.j]])
    """
    for name, value in (("n_rows", n_rows), ("n_cols", n_cols)):
        if isinstance(value, bool) or not isinstance(value, int | np.integer):
            msg = f"{name} must be an integer, got {type(value).__name__}"
            raise TypeError(msg)
        if value <= 0:
            msg = f"{name} must be positive, got {value}"
            raise ValueError(msg)
    return np.zeros((n_rows, n_cols), dtype=dtype)
