#define LOT7P_STACK_ENTRY
#include "matherr.h"

/* This helper is called by the x87 power routines. The domain and range
   cases below all report function 7 (pow) and select the returned value. */
#define POWER 7

double lot7p_power_error(double, double, unsigned char);
#pragma aux lot7p_power_error parm routine [] value [8087] modify exact []
double lot7p_power_error(double x, double y, unsigned char reason)
{
    unsigned code;
    double result;

    if (reason <= 1) {
        if (reason == 0) {
            if (y > 0.0) {
zero:
                result = 0.0;
                goto done;
            }
            code = y < 0.0 ? (POWER | DOMAIN_ERROR | POSITIVE_HUGE)
                           : (POWER | DOMAIN_ERROR | RETURN_ONE);
        } else {
            code = POWER | DOMAIN_ERROR | RETURN_ZERO;
        }
    } else {
        if (y <= 0.0)
            goto zero;
        code = x > 0.0 ? (POWER | RANGE_OVER | POSITIVE_HUGE)
                       : (POWER | RANGE_OVER | NEGATIVE_HUGE);
    }
    result = lot7p_math2_error(code, &x, &y);
done:
    return result;
}
