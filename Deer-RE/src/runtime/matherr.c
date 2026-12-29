#include "rterror.h"

/* The default handler declines the error. _matherr prints the
   diagnostic and sets errno when this hook returns zero. */
int matherr(MathException *exception)
{
    (void)exception;
    return 0;
}
