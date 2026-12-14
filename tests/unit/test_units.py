import math

from fracflow import units


def test_darcy_matches_the_standard_value():
    # 1 D = 9.869233e-13 m^2 (standard conversion, quoted to 7 significant digits)
    assert math.isclose(units.DARCY, 9.869233e-13, rel_tol=1e-7)
    assert math.isclose(units.MILLIDARCY, units.DARCY / 1000.0, rel_tol=1e-15)


def test_pressure_constants():
    assert units.BAR == 1.0e5
    assert units.MEGAPASCAL == 1.0e6
    # 1 psi = 0.45359237 kg * 9.80665 m/s^2 / (0.0254 m)^2, exact by definition
    expected = 0.45359237 * 9.80665 / 0.0254**2
    assert math.isclose(units.PSI, expected, rel_tol=1e-12)


def test_time_constants():
    assert units.DAY == 24 * units.HOUR
    assert math.isclose(units.YEAR, 365.25 * units.DAY, rel_tol=1e-15)


def test_round_trip_to_field_units():
    pressure = 250 * units.BAR
    assert math.isclose(pressure / units.BAR, 250.0, rel_tol=1e-15)
