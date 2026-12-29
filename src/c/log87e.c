/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#include "rterror.h"

double __log87_err(double x, unsigned code)
{
    code &= FUNCTION_MASK;
    if (code != FUNCTION_ACOSH && x == 0.0)
        code |= NEGATIVE_HUGE | REPORT_SINGULAR;
    else
        code |= NEGATIVE_HUGE | REPORT_DOMAIN;
    return __math1err(code, &x);
}
