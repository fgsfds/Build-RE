#include "MCRUN.H"

uint8 mc_get_last_operation(void);
#pragma aux mc_get_last_operation value [al] modify exact [eax]

uint8 mc_get_last_operation(void)
{
    return mc_last_operation;
}
