.. _benchmarks:

Benchmarks
==========

The following plots compare the performance of `moocore`_, `pymoo`_, `BoTorch`_, `DESDEO`_, `paretoset`_, `Nevergrad`_, `jMetalPy`_, `fast-pareto`_, `Optuna`_, `moarchiving`_, `patatune`_ and `pygmo`_.

Other Python packages are not included in the comparison because they are based
on these packages for the functionality benchmarked, so they are **at least as
slow** as them. For example `Xopt`_ and `BoFire`_ use `BoTorch`_, `pysamoo`_ is
an extension of `pymoo`_.  We do not include functions from the Bayesian
optimization toolbox `trieste`_, because it is much slower than `BoTorch`_ and
too slow to run the benchmarks in a reasonable time
(https://github.com/secondmind-labs/trieste/issues/917).  Similarly, we do not
include `paretobench`_ because it is always slower than `BoTorch`_ for
identifying nondominated points and more than 2000 times slower than `moocore`_
for computing the hypervolume in 3D
(https://github.com/electronsandstuff/ParetoBench/issues/57), which is too slow
to include in the benchmarks.

Not all packages provide the same functionality. For example, `pymoo`_ does not
provide the :ref:`epsilon indicator <epsilon_metric>`. `BoTorch`_ and
`paretobench`_ only provide the hypervolume. `paretoset`_ and `fast-pareto`_
only identify nondominated points.  `DESDEO`_, `DEAP`_, and `jMetalPy`_ use
`moocore`_ for computing the hypervolume, but other functionality, such as
filtering dominated points, is still slower than `moocore`_.  Recent versions
of `seqme`_ and `pymoo`_ (≥0.6.2) already use `moocore`_ for most functionality
benchmarked here.

We would also like to benchmark `platypus`_, but its API is too different from
other packages. For example, it only supports filtering dominated points by
creating a new list of points, but it cannot identify their position in the
input. It cannot calculate hypervolume without normalization.  It doesn't
support :obj:`~numpy.typing.ArrayLike` inputs.

The source code for the benchmarks below can be found at https://github.com/multi-objective/moocore/tree/main/python/benchmarks .

.. _bench-ndom:

Identifying nondominated points
-------------------------------

The following plots compare the speed of finding nondominated solutions, equivalent to :func:`moocore.is_nondominated`. We test both ``keep_weakly=False`` (the default) and ``keep_weakly=True``. The former is only supported by `BoTorch`_ and `paretoset`_. Thus, for the purpose of benchmarking the other packages with ``keep_weakly=False``, we remove duplicated points from the data and exclude this time from the results. This makes all packages, except `moocore`_, `BoTorch`_ and `paretoset`_, seem faster than they actually are, because the user is forced to remove duplicated points when using them.

Benchmarks ``'cube'``, ``'dominates-next'``, and ``'dominates-prev'`` are generated using :func:`moocore.generate_sequence`, thus they contain far fewer nondominated points than the value shown in the x-axis, with the rest being dominated.  Such datasets benefit algorithms that are not bounded by sorting, because they can remove many dominated points in :math:`O(n)` time.

For 2D and 3D, the plots show that `moocore`_ is 10 times faster than `DESDEO`_ and `paretoset`_ and 100-1000 times faster than the other packages.
`fast-pareto`_ claims to implement a :math:`O(n\log n)` algorithm for 3D, but the benchmarks below indicate a :math:`O(n^2)` complexity, similar to other packages and significantly slower than `moocore`_.


|ndom_bench-test2D-200k| |wndom_bench-test2D-200k|

|ndom_bench-cube-2d| |wndom_bench-cube-2d|

|ndom_bench-dominates-next-2d| |wndom_bench-dominates-next-2d|

|ndom_bench-dominates-prev-2d| |wndom_bench-dominates-prev-2d|

|ndom_bench-ran3d-40k| |wndom_bench-ran3d-40k|

|ndom_bench-cube-3d| |wndom_bench-cube-3d|

|ndom_bench-concave-cliff-3d| |wndom_bench-concave-cliff-3d|

|ndom_bench-dominates-next-3d| |wndom_bench-dominates-next-3d|

|ndom_bench-dominates-prev-3d| |wndom_bench-dominates-prev-3d|


For dimensions larger than 3, :func:`moocore.is_nondominated` uses the
best-known :math:`O(n\log^{m-2} n)` algorithm.  `fast-pareto`_ claims to be
using a :math:`O(n\log^{m-2} n)` algorithm, but the benchmarks suggest that it
uses a :math:`O(m n^2)` algorithm, although slower than most other packages and
almost 100 times slower than `moocore`_.  The following plots with
``keep_weakly=True`` show that `moocore`_ is at least 10 times faster than the
other packages, even for 10D.

|wndom_bench-sphere-4d| |wndom_bench-concave-cliff-4d|

|wndom_bench-sphere-5d| |wndom_bench-rmnk-10d|





Similar results are obtained with ``keep_weakly=False``, however, this setting
is only supported by `moocore`_, `BoTorch`_ and `paretoset`_, thus the other
packages are actually slower to use than reported here, because the user is
forced to remove duplicated points when using them.

|ndom_bench-sphere-4d| |ndom_bench-concave-cliff-4d|

|ndom_bench-sphere-5d| |ndom_bench-rmnk-10d|


.. |ndom_bench-test2D-200k| image:: bench/ndom_bench-test2D-200k-time.png
   :width: 49%

.. |ndom_bench-cube-2d| image:: bench/ndom_bench-cube-2d-time.png
   :width: 49%

.. |ndom_bench-dominates-next-2d| image:: bench/ndom_bench-dominates-next-2d-time.png
   :width: 49%

.. |ndom_bench-dominates-prev-2d| image:: bench/ndom_bench-dominates-prev-2d-time.png
   :width: 49%

.. |ndom_bench-ran3d-40k| image:: bench/ndom_bench-ran3d-40k-time.png
   :width: 49%

.. |ndom_bench-cube-3d| image:: bench/ndom_bench-cube-3d-time.png
   :width: 49%

.. |ndom_bench-concave-cliff-3d| image:: bench/ndom_bench-concave-cliff-3d-time.png
   :width: 49%

.. |ndom_bench-dominates-next-3d| image:: bench/ndom_bench-dominates-next-3d-time.png
   :width: 49%

.. |ndom_bench-dominates-prev-3d| image:: bench/ndom_bench-dominates-prev-3d-time.png
   :width: 49%

.. |ndom_bench-sphere-4d| image:: bench/ndom_bench-sphere-4d-time.png
   :width: 49%

.. |ndom_bench-concave-cliff-4d| image:: bench/ndom_bench-concave-cliff-4d-time.png
   :width: 49%

.. |ndom_bench-sphere-5d| image:: bench/ndom_bench-sphere-5d-time.png
   :width: 49%

.. |ndom_bench-rmnk-10d| image:: bench/ndom_bench-rmnk-10d-time.png
   :width: 49%

.. |wndom_bench-test2D-200k| image:: bench/wndom_bench-test2D-200k-time.png
   :width: 49%

.. |wndom_bench-cube-2d| image:: bench/wndom_bench-cube-2d-time.png
   :width: 49%

.. |wndom_bench-dominates-next-2d| image:: bench/wndom_bench-dominates-next-2d-time.png
   :width: 49%

.. |wndom_bench-dominates-prev-2d| image:: bench/wndom_bench-dominates-prev-2d-time.png
   :width: 49%

.. |wndom_bench-ran3d-40k| image:: bench/wndom_bench-ran3d-40k-time.png
   :width: 49%

.. |wndom_bench-cube-3d| image:: bench/wndom_bench-cube-3d-time.png
   :width: 49%

.. |wndom_bench-concave-cliff-3d| image:: bench/wndom_bench-concave-cliff-3d-time.png
   :width: 49%

.. |wndom_bench-dominates-next-3d| image:: bench/wndom_bench-dominates-next-3d-time.png
   :width: 49%

.. |wndom_bench-dominates-prev-3d| image:: bench/wndom_bench-dominates-prev-3d-time.png
   :width: 49%

.. |wndom_bench-sphere-4d| image:: bench/wndom_bench-sphere-4d-time.png
   :width: 49%

.. |wndom_bench-concave-cliff-4d| image:: bench/wndom_bench-concave-cliff-4d-time.png
   :width: 49%

.. |wndom_bench-sphere-5d| image:: bench/wndom_bench-sphere-5d-time.png
   :width: 49%

.. |wndom_bench-rmnk-10d| image:: bench/wndom_bench-rmnk-10d-time.png
   :width: 49%



.. _bench-ndsort:

Nondominated Sorting (Pareto ranking)
-------------------------------------

Nondominated sorting (or Pareto ranking) assigns a rank to each point according
to Pareto-optimality. It can be used to split a set of points into layers of
nondominated fronts.  For more details, see :func:`moocore.pareto_rank`.  This
function in `moocore`_ uses a :math:`O(n \log n)` algorithm for 2 dimensions
and a :math:`O(n^2\log n)` algorithm for 3 dimensions.  As the plots show, this
makes `moocore`_ significantly faster than `paretoset`_, `DESDEO`_ and
`pygmo`_.  With higher dimensions, `moocore`_ uses a :math:`O(n^2\log^{m-2}n)`
algorithm instead of the :math:`O(n^3)` algorithm in `paretoset`_, `DESDEO`_
(compiled with `Numba`_) and `pygmo`_ (which is implemented in C++).

Points are generated using :func:`~moocore.generate_sequence`. All packages,
except `moocore`_, are significantly slower for the ``each-dominates-next``
benchmark. They are even slower for ``each-dominates-previous`` data (not shown
here because they take too long).


|ndsort_bench-hypercube-uniform-2d-time| |ndsort_bench-within-concave-sphere-2d-time|

|ndsort_bench-each-dominates-next-2d-time| |ndsort_bench-glas2017,c=1-2d-time|


.. |ndsort_bench-each-dominates-next-2d-time| image:: bench/ndsort_bench-each-dominates-next-2d-time.png
   :width: 49%

.. |ndsort_bench-glas2017,c=1-2d-time| image:: bench/ndsort_bench-glas2017,c=1-2d-time.png
   :width: 49%

.. |ndsort_bench-hypercube-uniform-2d-time| image:: bench/ndsort_bench-hypercube-uniform-2d-time.png
   :width: 49%

.. |ndsort_bench-within-concave-sphere-2d-time| image:: bench/ndsort_bench-within-concave-sphere-2d-time.png
   :width: 49%

|ndsort_bench-hypercube-uniform-3d-time| |ndsort_bench-within-concave-sphere-3d-time|

|ndsort_bench-each-dominates-next-3d-time| |ndsort_bench-glas2017,c=1-3d-time|


.. |ndsort_bench-each-dominates-next-3d-time| image:: bench/ndsort_bench-each-dominates-next-3d-time.png
   :width: 49%

.. |ndsort_bench-glas2017,c=1-3d-time| image:: bench/ndsort_bench-glas2017,c=1-3d-time.png
   :width: 49%

.. |ndsort_bench-hypercube-uniform-3d-time| image:: bench/ndsort_bench-hypercube-uniform-3d-time.png
   :width: 49%

.. |ndsort_bench-within-concave-sphere-3d-time| image:: bench/ndsort_bench-within-concave-sphere-3d-time.png
   :width: 49%


|ndsort_bench-hypercube-uniform-4d-time| |ndsort_bench-within-concave-sphere-4d-time|

|ndsort_bench-each-dominates-next-4d-time| |ndsort_bench-glas2017,c=1-4d-time|


.. |ndsort_bench-each-dominates-next-4d-time| image:: bench/ndsort_bench-each-dominates-next-4d-time.png
   :width: 49%

.. |ndsort_bench-glas2017,c=1-4d-time| image:: bench/ndsort_bench-glas2017,c=1-4d-time.png
   :width: 49%

.. |ndsort_bench-hypercube-uniform-4d-time| image:: bench/ndsort_bench-hypercube-uniform-4d-time.png
   :width: 49%

.. |ndsort_bench-within-concave-sphere-4d-time| image:: bench/ndsort_bench-within-concave-sphere-4d-time.png
   :width: 49%

|ndsort_bench-hypercube-uniform-10d-time| |ndsort_bench-within-concave-sphere-10d-time|

|ndsort_bench-each-dominates-next-10d-time| |ndsort_bench-glas2017,c=1-10d-time|


.. |ndsort_bench-each-dominates-next-10d-time| image:: bench/ndsort_bench-each-dominates-next-10d-time.png
   :width: 49%

.. |ndsort_bench-glas2017,c=1-10d-time| image:: bench/ndsort_bench-glas2017,c=1-10d-time.png
   :width: 49%

.. |ndsort_bench-hypercube-uniform-10d-time| image:: bench/ndsort_bench-hypercube-uniform-10d-time.png
   :width: 49%

.. |ndsort_bench-within-concave-sphere-10d-time| image:: bench/ndsort_bench-within-concave-sphere-10d-time.png
   :width: 49%


.. _bench-hv:

Exact computation of hypervolume
--------------------------------

The following plots compare the speed of computing the :ref:`hypervolume indicator <hypervolume_metric>` in 3D, 4D, 5D and 6D. As the plots show, `moocore`_ is 100 times faster than the other packages, except `pygmo_`, and 1000 times faster than `BoTorch`_ and, by extension, `Xopt`_ and `BoFire`_.

Recent versions of `DESDEO`_, `DEAP`_ (≥1.4.4), `pymoo`_ (≥0.6.1.6) and `jMetalPy`_ (≥1.9.0) already use `moocore`_ for hypervolume computation.
The implementation in `patatune`_ appears to be wrong (https://github.com/cms-patatrack/patatune/issues/52).

For 3D, `Optuna`_ uses a :math:`O(n^2)` algorithm, while `moocore`_ uses the
best-known :math:`O(n\log n)` one, so the gap between the two will get
significantly larger with a larger number of points than those tested here.
`moarchiving`_ uses the same algorithms as `moocore`_ for 3D and 4D, but a pure
Python implementation, so it is still 10-100 times slower than `moocore`_'s C
implementation.  `pygmo`_ uses a C++ implementation and a different algorithm.
It becomes faster than `moocore`_ for dimensions larger than 5D.  `BoTorch`_
and `fast-pareto`_ are not included for more than 3 objectives because **they
are tens of thousands of times slower** than `moocore`_.


|hv_bench-DTLZLinearShape-3d| |hv_bench-concave-cliff-3d|

|hv_bench-DTLZLinearShape-4d| |hv_bench-concave-cliff-4d|

|hv_bench-DTLZLinearShape-5d| |hv_bench-concave-cliff-5d|

|hv_bench-DTLZLinearShape-6d| |hv_bench-concave-cliff-6d|

.. |hv_bench-DTLZLinearShape-3d| image:: bench/hv_bench-DTLZLinearShape.3d-time.png
   :width: 49%

.. |hv_bench-DTLZLinearShape-4d| image:: bench/hv_bench-DTLZLinearShape.4d-time.png
   :width: 49%

.. |hv_bench-DTLZLinearShape-5d| image:: bench/hv_bench-DTLZLinearShape.5d-time.png
   :width: 49%

.. |hv_bench-DTLZLinearShape-6d| image:: bench/hv_bench-DTLZLinearShape.6d-time.png
   :width: 49%

.. |hv_bench-concave-cliff-3d| image:: bench/hv_bench-concave-cliff-3d-time.png
   :width: 49%

.. |hv_bench-concave-cliff-4d| image:: bench/hv_bench-concave-cliff-4d-time.png
   :width: 49%

.. |hv_bench-concave-cliff-5d| image:: bench/hv_bench-concave-cliff-5d-time.png
   :width: 49%

.. |hv_bench-concave-cliff-6d| image:: bench/hv_bench-concave-cliff-6d-time.png
   :width: 49%

.. _bench-hvapprox:

Approximation of the hypervolume
--------------------------------

The following plots compare the accuracy and speed of approximating the
hypervolume with the various methods provided by :func:`moocore.hv_approx`. The
plots show that there is no clear winner, in terms of approximation error,
between methods ``Rphi-FWE+`` (default) and ``DZ2019-HW``, but both produce
consistently lower approximation errors than method ``DZ2019-MC``.  However, ``Rphi-FWE+`` is as fast as ``DZ2019-MC`` and both are consistently faster than ``DZ2019-HW``, in particular with higher number of objectives.

The exact computation of the hypervolume for less than 5D takes milliseconds
for thousands of points, whereas approximating the hypervolume is significantly
slower and, thus, not worth doing.

Approximating the hypervolume becomes more useful for dimensions higher than 5,
where the exact computation becomes noticeably slower with hundreds of points.
For such problems, method ``DZ2019-HW`` becomes significantly slower than
``Rphi-FWE+``.

|hvapprox_bench-DTLZLinearShape-6d-values| |hvapprox_bench-DTLZLinearShape-6d-time|

|hvapprox_bench-DTLZSphereShape-6d-values| |hvapprox_bench-DTLZSphereShape-6d-time|

|hvapprox_bench-ran-6d-values| |hvapprox_bench-ran-6d-time|

|hvapprox_bench-DTLZLinearShape-9d-values| |hvapprox_bench-DTLZLinearShape-9d-time|

|hvapprox_bench-ran-9d-values| |hvapprox_bench-ran-9d-time|

|hvapprox_bench-DTLZSphereShape-10d-values| |hvapprox_bench-DTLZSphereShape-10d-time|

.. |hvapprox_bench-DTLZSphereShape-6d-values| image:: bench/hvapprox_bench-DTLZSphereShape.6d-values.png
   :width: 49%

.. |hvapprox_bench-DTLZSphereShape-6d-time| image:: bench/hvapprox_bench-DTLZSphereShape.6d-time.png
   :width: 49%

.. |hvapprox_bench-DTLZLinearShape-6d-values| image:: bench/hvapprox_bench-DTLZLinearShape.6d-values.png
   :width: 49%

.. |hvapprox_bench-DTLZLinearShape-6d-time| image:: bench/hvapprox_bench-DTLZLinearShape.6d-time.png
   :width: 49%

.. |hvapprox_bench-ran-6d-values| image:: bench/hvapprox_bench-ran.6d-values.png
   :width: 49%

.. |hvapprox_bench-ran-6d-time| image:: bench/hvapprox_bench-ran.6d-time.png
   :width: 49%

.. |hvapprox_bench-DTLZLinearShape-9d-values| image:: bench/hvapprox_bench-DTLZLinearShape.9d-values.png
   :width: 49%

.. |hvapprox_bench-DTLZLinearShape-9d-time| image:: bench/hvapprox_bench-DTLZLinearShape.9d-time.png
   :width: 49%

.. |hvapprox_bench-ran-9d-values| image:: bench/hvapprox_bench-ran.9d-values.png
   :width: 49%

.. |hvapprox_bench-ran-9d-time| image:: bench/hvapprox_bench-ran.9d-time.png
   :width: 49%

.. |hvapprox_bench-DTLZSphereShape-10d-values| image:: bench/hvapprox_bench-DTLZSphereShape.10d-values.png
   :width: 49%

.. |hvapprox_bench-DTLZSphereShape-10d-time| image:: bench/hvapprox_bench-DTLZSphereShape.10d-time.png
   :width: 49%


Epsilon and IGD+ indicators
---------------------------

The following plots benchmark the speed of computing the :ref:`epsilon indicator  <epsilon_metric>` metric and :ref:`IGD+ indicator <igd_hausdorf>`. Although  the algorithms for computing these metrics are relatively simple and easy to vectorize in Python, the `moocore`_ implementation is still 10 to 100 times faster.

|fig_eps_bench| |fig_igd_plus_bench|

.. |fig_eps_bench| image:: bench/eps_bench-rmnk_10D_random_search-time.png
   :width: 48%

.. |fig_igd_plus_bench| image:: bench/igd_plus_bench-ran.1000pts.3d-time.png
   :width: 48%


Archiving Benchmarks
--------------------

See :ref:`Archiving Benchmarks  <benchmarks_archiving>`.


Non-Dominated Sorted Archiving Benchmarks
-----------------------------------------

See :ref:`NDSortedArchive Benchmarks  <benchmarks_nds_archive>`.


.. _BoFire: https://experimental-design.github.io/bofire/
.. _BoTorch: https://botorch.org/
.. _DEAP: https://deap.readthedocs.io/en/master/
.. _DESDEO: https://desdeo.readthedocs.io/en/latest/
.. _Nevergrad: https://facebookresearch.github.io/nevergrad/
.. _Numba: https://numba.pydata.org/numba-doc/dev/index.html
.. _Optuna: https://optuna.org/
.. _Xopt: https://xopt.xopt.org/index.html
.. _fast-pareto: https://github.com/nabenabe0928/fast-pareto
.. _jMetalPy: https://jmetal.github.io/jMetalPy/index.html
.. _dmosopt: https://dmosopt.github.io/dmosopt/
.. _moarchiving: https://cma-es.github.io/moarchiving/
.. _moocore: https://multi-objective.github.io/moocore/python/
.. _paretobench: https://github.com/electronsandstuff/ParetoBench
.. _paretoset: https://github.com/tommyod/paretoset
.. _patatune: https://cms-patatrack.github.io/patatune/
.. _platypus: https://github.com/Project-Platypus/Platypus
.. _pygmo: https://esa.github.io/pygmo2/
.. _pymoo: https://pymoo.org/
.. _pysamoo: https://anyoptimization.com/projects/pysamoo/
.. _seqme: https://seqme.readthedocs.io
.. _trieste: https://secondmind-labs.github.io/trieste
