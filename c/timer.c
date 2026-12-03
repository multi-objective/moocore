/*************************************************************************

 Global timer functions.

*************************************************************************/

// Expose POSIX clocks in strict C mode, including older BSD headers.
#if !defined(_POSIX_C_SOURCE) && (!defined(_WIN32) || defined(__CYGWIN__))
#define _POSIX_C_SOURCE 200112L
#endif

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
// Include only the minimum from windows.h
#define WIN32_LEAN_AND_MEAN
#endif

#if !defined(_WIN32) || defined(__CYGWIN__)
#include <time.h> // for clock_gettime and CLOCK_MONOTONIC
#include <sys/resource.h> // for getrusage
#else
#include <windows.h>

static double qp_frequency = 0;

static inline uint64_t
FILETIME_to_ticks(FILETIME ft)
{
    return ((uint64_t)ft.dwHighDateTime << 32) | (uint64_t)ft.dwLowDateTime;
}
#endif

#include "timer.h"
#include "maxminclamp.h"

static inline double
get_wall_time(void)
{
#if defined(_WIN32) && !defined(__CYGWIN__)
    LARGE_INTEGER counter, frequency;
    if (qp_frequency == 0 && QueryPerformanceFrequency(&frequency))
        qp_frequency = (double)frequency.QuadPart;
    if (likely(qp_frequency > 0 && QueryPerformanceCounter(&counter)))
        return (double)counter.QuadPart / qp_frequency;
#else
    struct timespec tp;
    if (likely(clock_gettime(CLOCK_MONOTONIC, &tp) == 0))
        return (double)tp.tv_sec + (double)tp.tv_nsec / 1e9;
#endif
    return HUGE_VAL;
}

static inline double
get_virtual_time(void)
{
#if defined(_WIN32) && !defined(__CYGWIN__)
    FILETIME starttime, exittime, kerneltime, usertime;
    if (likely(GetProcessTimes(
                   GetCurrentProcess(),
                   &starttime, &exittime, &kerneltime, &usertime) != 0)) {
        uint64_t total_ticks = FILETIME_to_ticks(kerneltime) + FILETIME_to_ticks(usertime);
        return (double)total_ticks / 1e7; // 100-ns units -> seconds
    }
#else
#if defined(__linux__) && defined(CLOCK_PROCESS_CPUTIME_ID)
    struct timespec tp;
    if (likely(clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &tp) == 0))
        return (double)tp.tv_sec + (double)tp.tv_nsec / 1e9;
#endif
    struct rusage res;
    if (likely(getrusage(RUSAGE_SELF, &res) == 0)) {
        // Convert everything to microseconds.
        int64_t total_usec = ((int64_t)res.ru_utime.tv_sec + (int64_t)res.ru_stime.tv_sec) * 1000000
            + (int64_t)res.ru_utime.tv_usec + (int64_t)res.ru_stime.tv_usec;
        // Convert total microseconds to seconds as double
        return (double)total_usec / 1e6;
    }
#endif
    return HUGE_VAL;
}

static inline double
get_time(TIMER_TYPE type)
{
    return (type == REAL_TIME) ? get_wall_time() : get_virtual_time();
}

static double virtual_time, real_time;
static double stop_virtual_time, stop_real_time;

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
