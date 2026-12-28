#include "ACTIONS.H"

int action_lookup(const char *name)
{
    int i;

    for (i = 0; i < ACTION_COUNT; i++)
        if (!stricmp(name, action_names[i]))
            return i;
    return -1;
}
