#define LOT7P_STACK_ENTRY
#include "matherr.h"

/* The low byte is the caller's math function ID. The Watcom routine
   returns in ST0 and removes the double and one argument slot. */
double lot7p_input_error(double, unsigned char);
#pragma aux lot7p_input_error parm routine [] value [8087] modify exact []
double lot7p_input_error(double x, unsigned char function)
{
    unsigned code, base;
    double result;

    switch (function) {
    case 1: /* acos */
    case 2: /* asin */
    case 3: /* sqrt */
        result = lot7p_math1_error((unsigned char)(DOMAIN_ERROR | function) | RETURN_ZERO, &x);
        goto done;
    case 4: /* exp */
        if (x < 0.0) {
            result = 0.0;
            goto done;
        }
        /* fall through */
    default:
        base = function | RANGE_OVER;
        code = base | POSITIVE_HUGE;
        if (function == 6 && x < 0.0) /* sinh */
            code = base | NEGATIVE_HUGE;
    }
    result = lot7p_math1_error(code, &x);
done:
    return result;
}
