#include "ACTIONS.H"

/* Callers supply a nonnegative action index. The retail check is signed. */
const char *action_name(int index)
{
    if (index < ACTION_COUNT)
        return action_names[index];
    return 0;
}
