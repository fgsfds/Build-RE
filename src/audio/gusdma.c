/* The programmed block and completion counter belong to GF1DMA.
 * Read the controller count before consuming the two volatile fields. */
#include "gf1dma.h"

extern unsigned long os_dma_count(int);
#pragma aux os_dma_count modify exact [eax];
extern unsigned short dx_mode(unsigned short);
#pragma aux dx_mode = parm [dx] value [dx] modify exact [];

unsigned gf1_amount_xferred(void)
{
    unsigned remaining;

    if (dx_mode(dma_parms.direction) & 1)
        remaining = os_dma_count(0);
    else
        remaining = os_dma_count(1);
    if (remaining)
        dma_parms.done += dma_parms.block - remaining;
    return dma_parms.done;
}
