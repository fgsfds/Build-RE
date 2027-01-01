/* CLIB3R exports both access and _access at the same address. */
#include "dosacc.c"
#pragma aux dosret0 "_dosret0_";

int _access(const char *path, int mode)
{
    return access(path, mode);
}
