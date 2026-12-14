Contributing
============

Contributions are welcome: bug reports, scientific validation, new methods and
documentation fixes. Development is phase-gated (see the roadmap in the
:doc:`design/specification`), so please open an issue to discuss a change before
starting on a feature that belongs to a later phase.

1. Fork the repository and clone your fork.
2. Create a branch: ``git checkout -b your-feature-branch``.
3. Make your changes. Public functions and classes need NumPy-style docstrings,
   because they feed the :doc:`reference/index`, and new behaviour needs tests.
4. Run ``just check``, ``just test`` and ``just docs`` before pushing.
5. Open a pull request against ``main`` describing the change and its purpose. User
   visible changes need an entry in :doc:`release`.

Reporting bugs
--------------

Open an issue at https://github.com/bgjx/frac-flow/issues and include your operating
system, Python version, a description of the problem, steps to reproduce it and any
error messages.

Conventions
-----------

Follow the :doc:`theory/conventions` (SI units, ``(ny, nx)`` arrays, injection-positive
wells, non-exceedance percentiles, ``Generator``-based randomness, explicit errors and
the one-way layering). Numerical features are accepted only with a comparison against an
analytical or independent reference and a stated tolerance, never on the grounds that
the code runs.

Docstring style
---------------

Docstrings use the `NumPy convention
<https://numpydoc.readthedocs.io/en/latest/format.html>`_ only. Ruff enforces it
(``pydocstyle`` rules with ``convention = "numpy"``) and Google style is not rendered.
Document every parameter as ``name : type`` with its unit, with Parameters, Returns,
Raises, Notes (equations as ``.. math::``) and Examples sections where they apply. See
:mod:`fracflow.random` for a reference example. Examples are doctests and run with the
tests.

.. code-block:: python

   def diffusion_length(eta: float, time: float) -> float:
       """Pressure diffusion length.

       Parameters
       ----------
       eta : float
           Hydraulic diffusivity in m^2/s.
       time : float
           Elapsed time in s.

       Returns
       -------
       float
           ``sqrt(eta * time)`` in m.
       """
