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

/** @brief Estimate hypervolume using random directions generated from a normal distribution.
 * @param data Contiguous rows of objective values.
 * @param npoints Number of input points.
 * @param nobjs Number of objectives per point.
 * @param ref Reference point with nobjs coordinates.
 * @param maximise Array of nobjs flags, true for each maximized objective.
 * @param nsamples Number of sampled directions.
 * @param random_seed Seed for the random generator.
 * @return Estimated dominated hypervolume.
 */
MOOCORE_API double hv_approx_normal(
    const double * restrict data, size_t npoints, dimension_t nobjs,
    const double * restrict ref, const boolvec * restrict maximise,
    uint_fast32_t nsamples, uint32_t random_seed);
/** @brief Estimate hypervolume using Hua–Wang low-discrepancy directions.

   Jingda Deng, Qingfu Zhang (2019). "Approximating Hypervolume and Hypervolume
   Contributions Using Polar Coordinate". IEEE Transactions on Evolutionary
   Computation, 23(5), 913–918. doi:10.1109/tevc.2019.2895108 .
   See hv_approx_normal() for the shared input parameters.
*/
MOOCORE_API double hv_approx_hua_wang(
    const double * restrict data, size_t npoints, dimension_t nobjs,
    const double * restrict ref, const boolvec * restrict maximise,
    uint_fast32_t nsamples);
/** @brief Estimate hypervolume using Rphi+ low-discrepancy directions.

   Manuel López-Ibáñez (2026). "Approximating the Hypervolume Indicator using
   Fast Quasi-Random Low-Discrepancy Sequences".  Proceeding of the Genetic and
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
