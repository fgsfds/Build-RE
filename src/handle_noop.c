/* Default MemCheck allocation callback. The caller discards both arguments. */
#include "MCTRACK.H"

void __cdecl handle_noop(uint32 event, struct mc_allocation *record)
{
}
