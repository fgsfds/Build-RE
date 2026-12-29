#include "rtregion.h"

/* Adapted from Fate-RE's common_init.c for the DOS allocation step. */
void __CommonInit(void)
{
    _amblksiz = 0x8000;
}
