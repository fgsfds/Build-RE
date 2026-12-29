/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#include "rterror.h"

extern const double _HugeValue;
static const char *MathFuncNames[] = {
    "acos", "asin", "sqrt", "exp", "cosh", "sinh", "pow", "acosh",
    "log2", "log", "log10", "atanh", "atan2", "ipow", "dpowi", "cos",
    "sin", "tan", "y0", "y1", "yn", "mod", "cotan"
};

double __math1err(unsigned code, double *x)
{
    return __math2err(code, x, x);
}

double __math2err(unsigned code, double *x, double *y)
{
    MathException e;
    int type;

    e.arg1 = *x;
    e.arg2 = *y;
    /* Callers supply at least one exception flag. */
    if (code & REPORT_DOMAIN)
        type = MATH_DOMAIN;
    else if (code & REPORT_SINGULAR)
        type = MATH_SINGULARITY;
    else if (code & REPORT_OVERFLOW)
        type = MATH_OVERFLOW;
    else if (code & REPORT_UNDERFLOW)
        type = MATH_UNDERFLOW;
    else if (code & REPORT_PARTIAL)
        type = MATH_PARTIAL_LOSS;
    else if (code & REPORT_TOTAL)
        type = MATH_TOTAL_LOSS;
    e.type = type;
    e.name = MathFuncNames[(code & FUNCTION_MASK) - 1];
    if (code & NEGATIVE_HUGE)
        e.retval = -_HugeValue;
    else if (code & RETURN_ZERO)
        e.retval = 0.0;
    else if (code & RETURN_ONE)
        e.retval = 1.0;
    else if (code & POSITIVE_HUGE)
        e.retval = _HugeValue;
    else
        e.retval = *y;
    return _matherr(&e);
}
