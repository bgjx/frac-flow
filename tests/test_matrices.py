import numpy as np
import pytest

from geoapp.processing import zeros_matrix


def test_zeros_matrix_shape_dtype_and_values():
    matrix = zeros_matrix(4, 3)
    assert matrix.shape == (4, 3)
    assert matrix.dtype == np.float64
    assert not matrix.any()


def test_zeros_matrix_custom_dtype():
    assert zeros_matrix(2, 2, dtype=complex).dtype == np.complex128


@pytest.mark.parametrize(("n_rows", "n_cols"), [(0, 3), (3, 0), (-1, 3)])
def test_zeros_matrix_rejects_non_positive_sizes(n_rows, n_cols):
    with pytest.raises(ValueError, match="must be positive"):
        zeros_matrix(n_rows, n_cols)


@pytest.mark.parametrize("bad", [2.5, "3", None, True])
def test_zeros_matrix_rejects_non_integers(bad):
    with pytest.raises(TypeError, match="must be an integer"):
        zeros_matrix(bad, 3)
