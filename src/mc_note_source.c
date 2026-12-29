#include "MCRUN.H"

/* Record the caller before entering MemCheck's location operation. */
void __pascal mc_note_source(const char *file, uint32 line)
{
    mc_set_source(file, line);
    mc_enter(11);
    mc_leave();
}
