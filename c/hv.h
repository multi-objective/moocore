/*************************************************************************

 hv.h

 ---------------------------------------------------------------------

                          Copyright (C) 2005-2006, 2025
                    Carlos M. Fonseca <cmfonsec@dei.uc.pt>
          Manuel Lopez-Ibanez <manuel.lopez-ibanez@manchester.ac.uk>
                       Luis Paquete <paquete@dei.uc.pt>

 This Source Code Form is subject to the terms of the Mozilla Public
 License, v. 2.0. If a copy of the MPL was not distributed with this
 file, You can obtain one at https://mozilla.org/MPL/2.0/.

 ----------------------------------------------------------------------


*************************************************************************/
#ifndef HV_H_
#define HV_H_

#include <stdbool.h>
#include "libmoocore-config.h"

#define HV_INEX_MAX_ROWS 12

// C++ needs to know that types and declarations are C, not C++.
BEGIN_C_DECLS

/** @brief Compute the dominated hypervolume for minimization objectives.
 * @param data Contiguous rows of objective values.
 * @param n Number of points in data.
 * @param d Number of objectives per point.
 * @param ref Reference point with d coordinates.
 * @return Dominated volume bounded by ref.
 */
MOOCORE_API double fpli_hv(const double * restrict data, size_t n, dimension_t d, const double * restrict ref);
/** @brief Compute the hypervolume contribution of each point for minimization objectives.
 * @param hvc Output array with one entry per input point.
 * @param points Contiguous rows of objective values.
 * @param n Number of points.
 * @param d Number of objectives per point.
 * @param ref Reference point with d coordinates.
 * @param ignore_dominated Whether to exclude dominated points from contribution calculations.
 * @return Total dominated hypervolume.
 */
MOOCORE_API double hv_contributions(double * restrict hvc, double * restrict points,
                                    size_t n, dimension_t d, const double * restrict ref, bool ignore_dominated);
END_C_DECLS

#endif // HV_H_
