/*************************************************************************

 hv_approx.h

*************************************************************************/
#ifndef HV_APPROX_H_
#define HV_APPROX_H_

#include <stdbool.h>
#include <stdint.h> // uint_fast32_t, uint32_t
#include "libmoocore-config.h"

// C++ needs to know that types and declarations are C, not C++.
BEGIN_C_DECLS

/**
 * Estimate dominated hypervolume using normally distributed random directions.
 *
 * `data` holds `npoints` contiguous rows of `nobjs` objective values. `ref` is the
 * reference point with `nobjs` coordinates. `maximise` holds one flag per
 * objective, with `true` for each maximized objective. The function samples
 * `nsamples` directions using `random_seed`.
 */
MOOCORE_API double hv_approx_normal(
    const double * restrict data, size_t npoints, dimension_t nobjs,
    const double * restrict ref, const boolvec * restrict maximise,
    uint_fast32_t nsamples, uint32_t random_seed);
/**
   Estimate hypervolume using Hua–Wang low-discrepancy directions.

   Jingda Deng, Qingfu Zhang (2019).
   "Approximating Hypervolume and Hypervolume Contributions Using Polar Coordinate".
   IEEE Transactions on Evolutionary Computation, 23(5), 913–918. doi:10.1109/tevc.2019.2895108 .
   See hv_approx_normal() for the shared input parameters.
*/
MOOCORE_API double hv_approx_hua_wang(
    const double * restrict data, size_t npoints, dimension_t nobjs,
    const double * restrict ref, const boolvec * restrict maximise,
    uint_fast32_t nsamples);
/**
   Estimate hypervolume using Rphi+ low-discrepancy directions.

   Manuel López-Ibáñez (2026).
   "Approximating the Hypervolume Indicator using Fast Quasi-Random Low-Discrepancy Sequences".
   Proceeding of the Genetic and
   Evolutionary Computation Conference, GECCO 2026.
   https://doi.org/10.1145/3795095.3805198
   See hv_approx_normal() for the shared input parameters.
*/
MOOCORE_API double hv_approx_rphi_fang_wang_plus(
    const double * restrict data, size_t npoints, dimension_t nobjs,
    const double * restrict ref, const boolvec * restrict maximise,
    uint_fast32_t nsamples);

END_C_DECLS
#endif // HV_APPROX_H_
