"""Sedimentary rock models for petroleum-system work.

A deliberately small example of pydantic models with inheritance:
:class:`SedimentaryRock` holds what every rock shares, and :class:`Sandstone`,
:class:`Shale` and :class:`Limestone` add their own attributes and defaults.

All units are SI (kg/m^3) and fractions are dimensionless values in ``[0, 1]``.
"""

from typing import ClassVar, Self

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["Limestone", "Sandstone", "SedimentaryRock", "Shale"]


class SedimentaryRock(BaseModel):
    """Parent class for sedimentary rocks.

    Instances are immutable and reject unknown fields, so a typo such as
    ``porsity=0.2`` raises an error instead of being ignored.

    Parameters
    ----------
    porosity : float
        Pore volume as a fraction of bulk volume, in ``[0, 1]``.
    grain_density : float
        Density of the solid grains in kg/m^3.

    Attributes
    ----------
    petroleum_role : str
        Typical role in a petroleum system. Set by each subclass.

    Examples
    --------
    >>> rock = SedimentaryRock(porosity=0.2, grain_density=2650.0)
    >>> rock.bulk_density(fluid_density=1000.0)
    2320.0
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    petroleum_role: ClassVar[str] = "unspecified"

    porosity: float = Field(ge=0, le=1)
    grain_density: float = Field(gt=0)

    def bulk_density(self, fluid_density: float = 1000.0) -> float:
        """Density of the rock with its pores filled by a fluid.

        Parameters
        ----------
        fluid_density : float, optional
            Density of the pore fluid in kg/m^3. Defaults to water (1000).

        Returns
        -------
        float
            ``(1 - porosity) * grain_density + porosity * fluid_density`` in
            kg/m^3.
        """
        return (1 - self.porosity) * self.grain_density + self.porosity * fluid_density

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        """Create a rock from a plain dictionary, with validation.

        Parameters
        ----------
        data : dict
            Field names and values.

        Returns
        -------
        SedimentaryRock
            An instance of the class this method is called on.
        """
        return cls.model_validate(data)


class Sandstone(SedimentaryRock):
    """Sandstone, a typical reservoir rock.

    Parameters
    ----------
    porosity : float
        Pore volume fraction in ``[0, 1]``.
    grain_density : float, optional
        Grain density in kg/m^3. Defaults to 2650 (quartz).
    quartz_fraction : float, optional
        Quartz content as a fraction of the solid volume. Defaults to 0.8.

    Examples
    --------
    >>> Sandstone(porosity=0.25).petroleum_role
    'reservoir'
    """

    petroleum_role: ClassVar[str] = "reservoir"

    grain_density: float = Field(default=2650.0, gt=0)
    quartz_fraction: float = Field(default=0.8, ge=0, le=1)


class Shale(SedimentaryRock):
    """Shale, a typical source and seal rock.

    Parameters
    ----------
    porosity : float
        Pore volume fraction in ``[0, 1]``.
    grain_density : float, optional
        Grain density in kg/m^3. Defaults to 2700.
    toc : float, optional
        Total organic carbon in weight percent, in ``[0, 100]``. Defaults to 2.

    Examples
    --------
    >>> Shale(porosity=0.1, toc=4.5).toc
    4.5
    """

    petroleum_role: ClassVar[str] = "source / seal"

    grain_density: float = Field(default=2700.0, gt=0)
    toc: float = Field(default=2.0, ge=0, le=100)


class Limestone(SedimentaryRock):
    """Limestone, a typical carbonate reservoir rock.

    Parameters
    ----------
    porosity : float
        Pore volume fraction in ``[0, 1]``.
    grain_density : float, optional
        Grain density in kg/m^3. Defaults to 2710 (calcite).
    calcite_fraction : float, optional
        Calcite content as a fraction of the solid volume. Defaults to 0.95.

    Examples
    --------
    >>> Limestone(porosity=0.1).model_dump()
    {'porosity': 0.1, 'grain_density': 2710.0, 'calcite_fraction': 0.95}
    """

    petroleum_role: ClassVar[str] = "reservoir"

    grain_density: float = Field(default=2710.0, gt=0)
    calcite_fraction: float = Field(default=0.95, ge=0, le=1)
