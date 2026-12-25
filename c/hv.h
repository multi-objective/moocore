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

/**
 * Compute the dominated hypervolume for minimization objectives.
 *
 * `data` holds `n` contiguous rows of `d` objective values. `ref` is the reference
 * point with `d` coordinates. The result is the volume bounded by `ref`.
 */
MOOCORE_API double fpli_hv(const double * restrict data, size_t n, dimension_t d, const double * restrict ref);
/**
 * Compute each point's hypervolume contribution for minimization objectives.
 *
 * `points` holds `n` contiguous rows of `d` objective values. `ref` is the reference
 * point with `d` coordinates. The function writes one contribution per point to
 * `hvc` and returns the total dominated hypervolume. Set `ignore_dominated` to
 * exclude dominated points from contribution calculations.
 */
MOOCORE_API double hv_contributions(double * restrict hvc, double * restrict points,
                                    size_t n, dimension_t d, const double * restrict ref, bool ignore_dominated);
END_C_DECLS

#endif // HV_H_
