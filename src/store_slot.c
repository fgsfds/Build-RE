#include "DBGVAR.H"

void store_slot(unsigned index, unsigned value)
{
    if (index <= 9)
        debug.slots[index] = value;
}
