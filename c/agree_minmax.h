#ifndef MINMAX_H
#define MINMAX_H
/****************************************************************************

 Support for mixed minimization/maximization of objectives.

 FIXME: The current approach is far from ideal!

 - Most of the code assumes minimization, so AGREE_MAXIMISE requires (typically
   but not always) to multiply by -1. However, AGREE_MAXIMISE=1, which is not
   what we need.
 - The ability to ignore some columns is not consistently implemented and it is not accessible from R/Python.
   It is probably better to remove the columns explicitly before doing any computations
   and not handle ignored columns in each individual function.
 - The agree argument is (always?) redundant. It may be faster to specialize for
   minimization and convert all inputs to minimization. See force_agree_minimize().

****************************************************************************/
#include <math.h> // copysign

#include "config.h"
#include "gcc_attribs.h"

enum objs_agree_t { AGREE_MINIMISE = -1, AGREE_NONE = 0, AGREE_MAXIMISE = 1 };

static inline enum objs_agree_t
check_all_minimize_maximize(const int * restrict minmax, dimension_t dim)
{
    bool all_minimize = (minmax[0] < 0);
    bool all_maximize = (minmax[0] > 0);
    assert(!all_maximize || !all_minimize);
    if (all_minimize) {
        for (dimension_t d = 1; d < dim; d++) {
            if (minmax[d] >= 0)
                return AGREE_NONE;
        }
        return AGREE_MINIMISE;
    }
    if (all_maximize) {
        for (dimension_t d = 1; d < dim; d++) {
            if (minmax[d] <= 0)
                return AGREE_NONE;
        }
        return AGREE_MAXIMISE;
    }
    return AGREE_NONE;
}

/** Convert from bool vector to minmax vector.

    Using int entries allows GCC to vectorize loops that are conditional on
    minmax[d].  Using 'signed char' does not work in some targets, e.g,
    -march=tigerlake.
*/
static inline int *
minmax_from_boolvec(const boolvec * restrict maximise, dimension_t nobj)
{
    ASSUME(nobj > 0);
    int * minmax = malloc(nobj * sizeof(*minmax));
    for (dimension_t k = 0; k < nobj; k++) {
        minmax[k] = maximise[k] ? AGREE_MAXIMISE : AGREE_MINIMISE;
    }
    return minmax;
}

static inline boolvec *
new_boolvec_maximise(dimension_t nobj, bool maximise_all)
{
    ASSUME(nobj > 0);
    boolvec * maximise = malloc(nobj * sizeof(*maximise));
    for (dimension_t k = 0; k < nobj; k++)
        maximise[k] = maximise_all;
    return maximise;
}

static inline const int *
default_minmax(dimension_t nobj, int default_value)
{
    ASSUME(nobj > 0);
    ASSUME(default_value == AGREE_MINIMISE || default_value == AGREE_MAXIMISE);
    int * minmax = malloc(nobj * sizeof(*minmax));
    for (dimension_t i = 0; i < nobj; i++)
        minmax[i] = default_value;
    return minmax;
}

static inline const int *
minmax_minimise(dimension_t nobj)
{
    return default_minmax(nobj, AGREE_MINIMISE);
}

static inline const int *
minmax_maximise(dimension_t nobj)
{
    return default_minmax(nobj, AGREE_MAXIMISE);
}

static inline bool
minmax_alloc(const int * restrict * minmax, bool maximise_all_flag,
             dimension_t d)
{
    if (*minmax == NULL) {
        *minmax = maximise_all_flag ? minmax_maximise(d) : minmax_minimise(d);
        return true;
    }
    return false;
}


static __force_inline__ void
minmax_copy_rows(double * restrict dst, const double * restrict src,
                 size_t size, size_t dim, const double * restrict signs)
{
    for (size_t k = 0; k < size; k++) {
        // GCC generates vectorized AND+XOR without multiplication.
        for (size_t d = 0; d < dim; d++)
            dst[d] = src[d] * copysign(1.0, signs[d]);
        src += dim;
        dst += dim;
    }
}

/* Enter only after classification as AGREE_NONE.  Keep the larger mixed/drop
   implementation out of the common all-minimize/all-maximize paths. */
static const double *
minmax_copy_mixed(const double * restrict points, size_t size,
                  dimension_t * restrict dim_p, const int * restrict minmax)
{
    const dimension_t dim = *dim_p;
    ASSUME(dim < MOOCORE_DIMENSION_MAX);
    dimension_t prefix = 0;
    while (prefix < dim && minmax[prefix] != 0)
        prefix++;
    dimension_t new_dim = prefix;
    for (dimension_t d = prefix; d < dim; d++)
        if (minmax[d] != 0)
            new_dim++;

    ASSUME(new_dim > 1);
    double *pnew = malloc(new_dim * size * sizeof *pnew);
    double signs[MOOCORE_DIMENSION_MAX + 1];

    if (new_dim == dim) {
        // FIXME: AGREE_MAXIMISE should be -1 to avoid this loop.
        for (dimension_t d = 0; d < dim; d++)
            signs[d] = -(double)minmax[d];
        switch (dim) {
          case 2:
              minmax_copy_rows(pnew, points, size, 2, signs);
              break;
          case 3:
              minmax_copy_rows(pnew, points, size, 3, signs);
              break;
          case 4:
              minmax_copy_rows(pnew, points, size, 4, signs);
              break;
          default:
              minmax_copy_rows(pnew, points, size, dim, signs);
              break;
        }
    } else {
        /* Keep the contiguous prefix, then gather retained tail columns.
           Perform sign changes during the copy in both loops. */
        dimension_t idx[MOOCORE_DIMENSION_MAX + 1];
        // FIXME: AGREE_MAXIMISE should be -1 to avoid this loop.
        for (dimension_t d = 0; d < prefix; d++)
            signs[d] = -(double)minmax[d];
        dimension_t tail = 0;
        for (dimension_t d = prefix; d < dim; d++) {
            if (minmax[d] == 0)
                continue;
            idx[tail] = d;
            signs[prefix + tail] = -(double)minmax[d];
            tail++;
        }

        for (size_t k = 0; k < size; k++) {
            const double *src = points + k * dim;
            double *dst = pnew + k * new_dim;
            for (dimension_t d = 0; d < prefix; d++)
                dst[d] = src[d] * copysign(1.0, signs[d]);
            for (dimension_t t = 0; t < tail; t++)
                dst[prefix + t] = src[idx[t]] * copysign(1.0, signs[prefix + t]);
        }
        *dim_p = new_dim;
    }
    return pnew;
}

/**
   Maybe create a copy of points (with lower dimensionality) depending on the
   value of minmax.
*/
static inline const double *
force_agree_minimize(const double * restrict points, size_t size,
                     dimension_t * restrict dim_p,
                     _attr_maybe_unused enum objs_agree_t agree,
                     const int * restrict minmax)
{
    if (agree != AGREE_NONE)
        return points;

    const dimension_t dim = *dim_p;
    ASSUME(dim >= 2);

    const enum objs_agree_t actual = check_all_minimize_maximize(minmax, dim);
    if (actual == AGREE_MINIMISE)
        return points;
    if (actual == AGREE_MAXIMISE) {
        const size_t count = size * dim;
        double *pnew = malloc(count * sizeof *pnew);
        for (size_t i = 0; i < count; i++)
            pnew[i] = -points[i];
        return pnew;
    }
    return minmax_copy_mixed(points, size, dim_p, minmax);
}


#endif // MINMAX_H
