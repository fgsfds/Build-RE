/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#include "rterror.h"

/* The default handler declines the error. _matherr prints the
   diagnostic and sets errno when this hook returns zero. */
int matherr(MathException *exception)
{
    (void)exception;
    return 0;
}
