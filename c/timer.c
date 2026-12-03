/*************************************************************************

 Global timer functions.

*************************************************************************/
#include "config.h"
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include <assert.h>
#include <math.h> // HUGE_VAL
#if DEBUG >= 1
#include <stdio.h>
#endif

#if defined(_WIN32) && !defined(WIN32_LEAN_AND_MEAN)
#define WIN32_LEAN_AND_MEAN
#endif

#ifdef _MSC_VER
#include <time.h> // for struct timespec and timespec_get
#else
#include <sys/time.h> // for struct timeval and gettimeofday
#endif

#ifndef _WIN32
#include <sys/resource.h> // for getrusage
#else
/*
  Windows CPU timing adapted from a getrusage implementation according to:
  The Open Group Base Specifications Issue 6
  IEEE Std 1003.1, 2004 Edition

  THIS SOFTWARE IS NOT COPYRIGHTED

  This source code is offered for use in the public domain. You may
  use, modify or distribute it freely.

  This code is distributed in the hope that it will be useful but
  WITHOUT ANY WARRANTY. ALL WARRANTIES, EXPRESS OR IMPLIED ARE HEREBY
  DISCLAIMED. This includes but is not limited to warranties of
  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

  Contributed by:
  Ramiro Polla <ramiro@lisha.ufsc.br>

  Modified by:

  Manuel Lopez-Ibanez <manuel.lopez-ibanez@manchester.ac.uk>
    * Remove dependency with <sys/resources.h>

**************************************************************************/

/* Include only the minimum from windows.h */
#include <windows.h>

static inline uint64_t
FILETIME_to_usec(FILETIME ft)
{
    uint64_t ticks = ((uint64_t)ft.dwHighDateTime << 32)
        | (uint64_t)ft.dwLowDateTime;
    return ticks / 10ULL; // 100-ns -> us
}
#endif

#include "timer.h"
#include "maxminclamp.h"

static double virtual_time, real_time;
static double stop_virtual_time, stop_real_time;

static double get_wall_time(void)
{
#ifdef _MSC_VER
    struct timespec tp;
    if (likely(timespec_get(&tp, TIME_UTC) == TIME_UTC))
        return (double)tp.tv_sec + (double)tp.tv_nsec / 1e9;
#else
    struct timeval tp;
    if (likely(gettimeofday(&tp, NULL) == 0)) {
        // Convert everything to microseconds.
        int64_t total_usec = (int64_t)tp.tv_sec * 1000000 + (int64_t)tp.tv_usec;
        // Convert total microseconds to seconds as double
        return (double)total_usec / 1e6;
    }
#endif
    return HUGE_VAL;
}

static double get_virtual_time(void)
{
#ifdef _WIN32
    FILETIME starttime, exittime, kerneltime, usertime;
    if (GetProcessTimes(GetCurrentProcess(),
                        &starttime, &exittime, &kerneltime, &usertime) != 0) {
        uint64_t total_usec = FILETIME_to_usec(kerneltime)
            + FILETIME_to_usec(usertime);
        return (double)total_usec / 1e6;
    }
#else
    struct rusage res;
    if (getrusage(RUSAGE_SELF, &res) == 0) {
        // Convert everything to microseconds.
        int64_t total_usec = ((int64_t)res.ru_utime.tv_sec + (int64_t)res.ru_stime.tv_sec) * 1000000
            + (int64_t)res.ru_utime.tv_usec + (int64_t)res.ru_stime.tv_usec;
        // Convert total microseconds to seconds as double
        return (double)total_usec / 1e6;
    }
#endif
    return HUGE_VAL;
}

static double get_time(TIMER_TYPE type)
{
    return (type == REAL_TIME) ? get_wall_time() : get_virtual_time();
}

/*
 *  The virtual time of day and the real time of day are calculated and
 *  stored for future use.  The future use consists of subtracting these
 *  values from similar values obtained at a later time to allow the user
 *  to get the amount of time used by the backtracking routine.
 */

void Timer_start(void)
{
    real_time = get_wall_time();
    virtual_time = get_virtual_time();
}

/*
 *  Return the time used in seconds (either
 *  REAL or VIRTUAL time, depending on ``type'').
 */
double Timer_elapsed_virtual(void)
{
    double now = get_virtual_time();
    double timer_tmp_time = now - virtual_time;

#if DEBUG >= 4
    if (timer_tmp_time < 0.0) {
        fprintf(stderr, "%s: Timer_elapsed(): warning: "
                "negative increase in time (%.6g - %.6g = %.6g)\n",
                __FILE__, now, virtual_time, timer_tmp_time);
    }
#endif
    return MAX(timer_tmp_time, 0.0);
}

double Timer_elapsed_real (void)
{
    double now = get_wall_time();
    double timer_tmp_time = now - real_time;

#if DEBUG >= 2
    if (timer_tmp_time < 0.0) {
        fprintf(stderr, "%s: Timer_elapsed(): warning: "
                "negative increase in time (%.6g - %.6g = %.6g)\n",
                __FILE__, now, real_time, timer_tmp_time);
    }
#endif
    return MAX(timer_tmp_time, 0.0);
}

double Timer_elapsed( TIMER_TYPE type )
{
    return (type == REAL_TIME)
        ? Timer_elapsed_real()
        : Timer_elapsed_virtual();
}

void Timer_stop(void)
{
    stop_real_time = get_wall_time();
    stop_virtual_time = get_virtual_time();
}

void Timer_continue(void)
{
    double now = get_wall_time();
    double timer_tmp_time = now - stop_real_time;
#if DEBUG >= 2
    if (timer_tmp_time < 0.0) {
        fprintf(stderr, "%s: Timer_continue(): warning: "
                "negative increase in time (%.6g - %.6g = %.6g)\n",
                __FILE__, now, stop_real_time, timer_tmp_time);
    }
#endif

    if (timer_tmp_time > 0.0) real_time += timer_tmp_time;

    now = get_virtual_time();
    timer_tmp_time =  now - stop_virtual_time;
#if DEBUG >= 2
    if (timer_tmp_time < 0.0) {
        fprintf(stderr, "%s: Timer_continue(): warning: "
                "negative increase in time (%.6g - %.6g = %.6g)\n",
                __FILE__, now, stop_virtual_time, timer_tmp_time);
    }
#endif

    if (timer_tmp_time > 0.0) virtual_time += timer_tmp_time;
}


double timer_reset(Timer_t * restrict timer)
{
    double old = timer->start_time;
    timer->start_time = get_time(timer->type);
    return MAX(timer->start_time - old, 0.0);
}

Timer_t timer_start(TIMER_TYPE type)
{
    Timer_t timer;
    assert(type == REAL_TIME || type == VIRTUAL_TIME);
    timer.type = type;
    timer.start_time = get_time(type);
    return timer;
}

double timer_elapsed(const Timer_t * restrict timer)
{
    double now = get_time(timer->type);
    return MAX(now - timer->start_time, 0.0);
}

void timer_stop(Timer_t * restrict timer)
{
    timer->stop_time = get_time(timer->type);
}

void timer_continue(Timer_t * restrict timer)
{
    double now = get_time(timer->type);
    timer->start_time += MAX(now - timer->stop_time, 0.0);
}
