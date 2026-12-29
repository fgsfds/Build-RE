#include "MCSTACK.H"

/* Watcom's stack bounds are exclusive here. */
uint8 mc_in_stack(uint32 pointer)
{
    return pointer > _STACKLOW && pointer < _STACKTOP;
}
