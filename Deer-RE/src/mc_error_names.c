/* MemCheck numbers the status strings from zero. The generic message
 * for an unknown code is stored separately from this pointer table. */
#include "MCERROR.H"

char *mc_error_names[MC_ERROR_COUNT] = {
    "no error",
    "NULL source on copy",
    "NULL dest on copy",
    "buffer underwritten",
    "buffer overwritten",
    "memory leakage",
    "NULL ptr assignment",
    "dangling stack pointer",
    "stack frame overwritten",
    "MC internal message",
    "source & dest overlap",
    "invalid ptr used",
    "source overwrites dest",
    "out of memory!",
    "pointer causes GPF",
    "stack overflow",
    "free attempted on object",
    "close on invalid file handle",
    "copy to code area",
    "access of invalid heap ptr",
};
