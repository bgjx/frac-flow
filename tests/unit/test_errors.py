import pytest

from fracflow import errors


@pytest.mark.parametrize(
    ("error", "builtin"),
    [
        (errors.ConfigurationError, ValueError),
        (errors.DataError, ValueError),
        (errors.SolverError, RuntimeError),
        (errors.MassBalanceError, RuntimeError),
    ],
)
def test_errors_derive_from_the_base_and_the_matching_builtin(error, builtin):
    assert issubclass(error, errors.FracFlowError)
    assert issubclass(error, builtin)


def test_mass_balance_error_is_a_solver_error():
    assert issubclass(errors.MassBalanceError, errors.SolverError)


def test_library_errors_can_be_caught_together():
    with pytest.raises(errors.FracFlowError, match="bad value"):
        raise errors.ConfigurationError("bad value")
