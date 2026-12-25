#include <stdlib.h> // for NULL
#include <R.h>
#include <Rinternals.h>
#include <R_ext/Rdynload.h>
#include <R_ext/Visibility.h> // attribute_visible

// Not sure how to fix this warning. Also newer versions of Clang do not warn.
// warning: must specify at least one argument for '...' parameter of variadic macro
#if defined(__clang__)
#  pragma clang diagnostic push
#  pragma clang diagnostic ignored "-Wgnu-zero-variadic-macro-arguments"
#endif

// Supports 1-10 arguments
#define VA_NARGS_IMPL(_1, _2, _3, _4, _5, _6, _7, _8, _9, _10, N, ...) N
#define VA_NARGS(...) VA_NARGS_IMPL(__VA_ARGS__, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1)

#define DECLARE_CALL(NAME, ...)                                                \
    extern SEXP NAME(__VA_ARGS__);
#define DECLARE_CALL_VOID(NAME) DECLARE_CALL(NAME, void)
#include "init.h"
#undef DECLARE_CALL
#undef DECLARE_CALL_VOID


#define DECLARE_CALL(NAME, ...)                                                \
    {#NAME, (DL_FUNC) &NAME, VA_NARGS(__VA_ARGS__)},

#define DECLARE_CALL_VOID(NAME)                                                \
    {#NAME, (DL_FUNC) &NAME, 0},

static const R_CallMethodDef CallEntries[] = {
    #include "init.h"
    {NULL, NULL, 0}
};
#undef DECLARE_CALL
#undef DECLARE_CALL_VOID

#if defined(__clang__)
#  pragma clang diagnostic pop
#endif

void attribute_visible R_init_moocore(DllInfo *dll)
{
    R_registerRoutines(dll, NULL, CallEntries, NULL, NULL);
    R_useDynamicSymbols(dll, FALSE);
    R_forceSymbols(dll, TRUE);
}
