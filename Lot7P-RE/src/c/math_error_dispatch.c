#include "matherr.h"

extern const char *lot7p_function_names[21];
extern const double lot7p_huge;

double lot7p_math1_error(unsigned code, double *x)
{
    return lot7p_math2_error(code, x, x);
}

double lot7p_math2_error(unsigned code, double *x, double *y)
{
    struct math_error e;
    int type;

    e.arg1 = *x;
    e.arg2 = *y;
    /* The power and single-argument entries always set an error flag. */
    if (code & DOMAIN_ERROR)
        type = DOMAIN;
    else if (code & SINGULARITY)
        type = SINGULAR;
    else if (code & RANGE_OVER)
        type = OVERFLOW;
    else if (code & RANGE_UNDER)
        type = UNDERFLOW;
    else if (code & LOSS_PARTIAL)
        type = PARTIAL_LOSS;
    else if (code & LOSS_TOTAL)
        type = TOTAL_LOSS;
    e.type = type;
    e.name = lot7p_function_names[(code & FUNCTION_MASK) - 1];
    if (code & NEGATIVE_HUGE)
        e.result = -lot7p_huge;
    else if (code & RETURN_ZERO)
        e.result = 0.0;
    else if (code & RETURN_ONE)
        e.result = 1.0;
    else if (code & POSITIVE_HUGE)
        e.result = lot7p_huge;
    else
        e.result = *y;
    return lot7p_math_error_callback(&e);
}
