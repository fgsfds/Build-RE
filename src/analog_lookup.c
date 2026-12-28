#include "ACTIONS.H"
#include "cfgtext.h"

int analog_lookup(const char *name)
{
    if (!stricmp(name, cfg_turning))
        return 0;
    if (!stricmp(name, cfg_strafing))
        return 1;
    if (!stricmp(name, cfg_moving))
        return 5;
    if (!stricmp(name, cfg_looking))
        return 2;
    return -1;
}
