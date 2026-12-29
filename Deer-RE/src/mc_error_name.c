/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCERROR.H"

char *__pascal mc_error_name(unsigned);
#pragma aux (__pascal) mc_error_name modify exact [eax]

/* Callers pass a nonnegative error number. Keep the signed comparison. */
char *__pascal mc_error_name(unsigned error)
{
    if ((int)error < MC_ERROR_COUNT)
        return mc_error_names[error];
    return mc_unknown_error;
}
