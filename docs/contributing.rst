Contributing
============

Contributions are welcome: bug reports, scientific validation, new methods and
documentation fixes.

1. Fork the repository and clone your fork.
2. Create a branch: ``git checkout -b your-feature-branch``.
3. Make your changes. Public functions and classes need NumPy-style docstrings,
   because they feed the :doc:`reference/index`.
4. Run ``just check``, ``just test`` and ``just docs`` before pushing.
5. Open a pull request against ``main`` describing the change and its purpose.

Reporting bugs
--------------

Open an issue at https://github.com/bgjx/computational-geophysics-template/issues
and include your operating system, Python version, a description of the problem,
steps to reproduce it and any error messages.

Docstring style
---------------

Docstrings use the `NumPy convention
<https://numpydoc.readthedocs.io/en/latest/format.html>`_ only. Ruff enforces it
(``pydocstyle`` rules with ``convention = "numpy"``) and Google style is not rendered.
Document every parameter as ``name : type``, with Parameters, Returns, Raises and
Examples sections where they apply. See :mod:`geoapp.processing.matrices` for a
reference example. Examples are doctests and run with the tests.

.. code-block:: python

   def bandpass(data: np.ndarray, low: float, high: float) -> np.ndarray:
       """Apply a zero-phase Butterworth band-pass filter.

       Parameters
       ----------
       data : numpy.ndarray
           Input traces, shape ``(n_traces, n_samples)``.
       low, high : float
           Corner frequencies in Hz.

       Returns
       -------
       numpy.ndarray
           Filtered traces with the same shape as ``data``.
       """
