import pytest
from pydantic import ValidationError

from geoapp.modeling import Limestone, Sandstone, SedimentaryRock, Shale


def test_subclasses_inherit_from_the_parent():
    for cls in (Sandstone, Shale, Limestone):
        assert issubclass(cls, SedimentaryRock)


def test_subclass_defaults_and_roles():
    assert Sandstone(porosity=0.2).grain_density == 2650.0
    assert Shale(porosity=0.05).toc == 2.0
    assert Limestone(porosity=0.1).calcite_fraction == 0.95
    assert Sandstone.petroleum_role == "reservoir"
    assert Shale.petroleum_role == "source / seal"


def test_bulk_density_is_inherited():
    rock = Sandstone(porosity=0.2)
    assert rock.bulk_density() == pytest.approx(0.8 * 2650.0 + 0.2 * 1000.0)
    assert rock.bulk_density(fluid_density=800.0) == pytest.approx(2280.0)


@pytest.mark.parametrize(
    ("cls", "kwargs"),
    [
        (Sandstone, {"porosity": 1.5}),
        (Sandstone, {"porosity": -0.1}),
        (Shale, {"porosity": 0.1, "toc": 120.0}),
        (Limestone, {"porosity": 0.1, "grain_density": 0.0}),
    ],
)
def test_out_of_range_values_are_rejected(cls, kwargs):
    with pytest.raises(ValidationError):
        cls(**kwargs)


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError, match="Extra inputs"):
        Sandstone(porosity=0.2, porsity=0.3)


def test_instances_are_immutable():
    rock = Sandstone(porosity=0.2)
    with pytest.raises(ValidationError, match="frozen"):
        rock.porosity = 0.3


def test_from_dict_builds_the_calling_class():
    rock = Shale.from_dict({"porosity": 0.1, "toc": 3.0})
    assert type(rock) is Shale
    assert rock.toc == 3.0
